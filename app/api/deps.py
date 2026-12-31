"""API 계층의 의존성입니다. 요청마다 DB 연결을 빌리고, 로그인한 회원과 서비스 API 키를 확인합니다."""

import secrets
from collections.abc import Iterator
from typing import Annotated, Any

from fastapi import Depends, HTTPException
from fastapi.security import APIKeyHeader, HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import Settings
from app.core.deps import PoolDep, SettingsDep
from app.db.connection import Connection
from app.services import auth_service


# ---------- DB 연결은 요청마다 ----------
def get_connection(pool: PoolDep) -> Iterator[Connection]:
    """요청마다 연결 풀에서 DB 연결을 하나 빌리고, 요청이 끝나면 돌려줍니다."""
    with pool.connection() as connection:
        yield connection


# ConnectionDep: 엔드포인트 함수의 인자에 형식으로 적으면, FastAPI 가 get_connection 을 실행해 DB 연결을 넣어 줍니다
ConnectionDep = Annotated[Connection, Depends(get_connection)]


# ---------- 설명: 로그인 토큰 ----------
# 로그인 토큰: 로그인하면 서버가 발급하는 긴 문자열입니다. 요청마다 비밀번호 대신 보내고, 1시간 뒤 만료됩니다
# HTTPBearer: 요청 헤더 "Authorization: Bearer 토큰" 에서 토큰을 꺼냅니다. /docs 에는 Authorize 버튼이 생깁니다
# auto_error=False: 토큰이 없으면 None 을 전달합니다. 401 응답은 아래 get_user 가 보냅니다
bearer = HTTPBearer(auto_error=False)


# ---------- 로그인한 회원 확인 ----------
def get_user(
    pool: PoolDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> dict[str, Any]:
    """토큰으로 회원을 찾습니다. 토큰이 없거나 맞지 않으면 401 로 답합니다."""
    user = None
    if credentials:
        with pool.connection() as connection:  # 상담처럼 오래 걸리는 요청도 있어, 회원을 찾는 동안만 연결을 빌립니다
            user = auth_service.find_user(connection, credentials.credentials)
    if user is None:
        raise HTTPException(status_code=401, detail="로그인이 필요합니다.")
    return user


# UserDep: 인자의 형식으로 적은 엔드포인트는 로그인한 회원만 쓸 수 있습니다
UserDep = Annotated[dict[str, Any], Depends(get_user)]


# ---------- 설명: 401 과 403 ----------
# 401: 누가 보낸 요청인지 확인할 수 없을 때의 상태 코드입니다
# 403: 누구인지는 확인했지만 그 일을 할 권한이 없을 때의 상태 코드입니다


# ---------- 관리자 확인 ----------
def require_admin(user: UserDep) -> None:
    """회원의 역할이 admin 이 아니면 403 으로 답합니다."""
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="관리자만 쓸 수 있습니다.")


# ---------- 설명: 서비스 API 키 ----------
# 서비스 API 키: 우리 백엔드에 요청하는 프로그램(Next.js 서버, requests.http)이 헤더 X-API-Key 에 넣어 보내는 비밀 값입니다
# 로그인 토큰은 어느 회원인지, 서비스 API 키는 허락한 프로그램인지 확인합니다. 서버의 값은 .env 의 SERVICE_API_KEY 입니다
# 회원 가입은 누구나 할 수 있으므로, 비용이 드는 상담은 로그인만으로 막을 수 없습니다. 이 키는 화면을 거치지 않고 백엔드에 직접 보내는 요청을 막습니다
# APIKeyHeader: 정해 둔 이름의 헤더에서 값을 꺼냅니다. /docs 의 Authorize 에 입력 칸이 생깁니다
service_api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def has_service_api_key(settings: Settings, key: str | None) -> bool:
    """받은 값이 서버의 서비스 API 키와 같으면 True 를 돌려줍니다. 서버에 서비스 API 키가 없으면 언제나 False 입니다."""
    if settings.service_api_key is None or key is None:
        return False
    # compare_digest: 비교에 걸린 시간으로 비밀 값을 짐작하지 못하게 비교합니다
    return secrets.compare_digest(key.encode(), settings.service_api_key.get_secret_value().encode())


# ---------- 서비스 API 키 확인 ----------
# main.py 에서 상담 라우터와 관리자 라우터에 붙입니다. 401 로 답하면 뒤의 코드는 실행되지 않아 모델을 호출하지 않습니다
def require_service_api_key(settings: SettingsDep, key: Annotated[str | None, Depends(service_api_key_header)]) -> None:
    """서비스 API 키가 맞지 않으면 401 로 답합니다."""
    if not has_service_api_key(settings, key):
        raise HTTPException(status_code=401, detail="서비스 API 키가 필요합니다.")
