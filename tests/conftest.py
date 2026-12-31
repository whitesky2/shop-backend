"""여러 테스트 파일이 함께 쓰는 fixture 를 두는 파일입니다. pytest 가 자동으로 읽으므로 import 하지 않습니다.

테스트는 키 없이 실행됩니다. 진짜 모델 대신 Mock 모델을 쓰고, 서비스의 DB 대신 테스트용 PostgreSQL 을 씁니다.
"""

import os
from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient
from langchain_core.language_models import FakeListChatModel
from langchain_core.runnables import RunnableLambda
from langchain_typesafe import ChoiceAnswer, ClassifierResponse

from app.agents.shop_graph import Graph, build_graph
from app.core.deps import get_graph
from app.db.connection import Connection, open_pool, prepare_database
from app.main import app

SERVICE_API_KEY = "test-service-api-key"  # 테스트에서만 쓰는 서비스 API 키


# ---------- 테스트용 DB ----------
# TEST_DATABASE_URL: 테스트에서만 쓰는 PostgreSQL 의 주소입니다. CI 의 check job 이 PostgreSQL 컨테이너를 켜고 이 값을 전달합니다
# monkeypatch: 테스트하는 동안만 값을 바꾸고, 테스트가 끝나면 되돌리는 pytest 의 fixture 입니다
@pytest.fixture
def shop_db(monkeypatch: pytest.MonkeyPatch) -> Iterator[Connection]:
    """테스트마다 테이블을 새로 만들고 샘플 데이터를 넣습니다. 1번 상품의 재고는 4개로 정해 둡니다."""
    database_url = os.getenv("TEST_DATABASE_URL")
    if database_url is None:
        pytest.skip("테스트용 PostgreSQL 이 없어 건너뜁니다. CI 의 check job 에서 실행합니다")
    monkeypatch.setenv("DATABASE_URL", database_url)  # 서비스도 테스트용 DB 를 쓰게 합니다
    with open_pool(database_url) as pool, pool.connection() as connection:
        connection.execute("DROP SCHEMA public CASCADE")  # 앞 테스트가 만든 테이블을 모두 지웁니다
        connection.execute("CREATE SCHEMA public")
        prepare_database(connection)
        connection.execute("UPDATE products SET stock = 4 WHERE product_number = 1")
        yield connection


# ---------- Mock 모델을 넣은 상담 그래프 ----------
def make_choice(choice: str) -> ChoiceAnswer:
    """Jev 가 선택지 하나를 골랐을 때와 같은 형식의 답을 만듭니다."""
    return ChoiceAnswer(type="choice", choice=choice, probabilities={choice: 1.0}, confidence=1.0)


def pick_question_type(request: Any) -> ClassifierResponse:
    """질문에 든 낱말로 질문 유형을 고르는 가짜 분류기입니다. Jev 와 같은 형식으로 답합니다."""
    question = request["state"][-1].text
    question_type = "주문 문의" if "주문" in question else "상담원 연결" if "상담원" in question else "상품 추천"
    return ClassifierResponse(
        model="mock", answers={"question_type": make_choice(question_type), "category": make_choice("의자")}
    )


def get_mock_graph() -> Graph:
    """get_graph 대신 쓸 함수입니다. 체크포인터를 전달하지 않으므로 테스트의 대화는 저장되지 않습니다."""
    return build_graph(RunnableLambda(pick_question_type), FakeListChatModel(responses=["정해 둔 답입니다."]))


# ---------- 요청을 보내는 client ----------
# TestClient: 서버를 켜지 않고 앱에 요청을 보내는 도구입니다. with 로 열면 앱이 켜질 때의 준비도 실행합니다
# dependency_overrides: 의존성 함수를 테스트용 함수로 바꾸는 FastAPI 의 딕셔너리입니다
@pytest.fixture
def client(shop_db: Connection, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    """테스트용 DB 와 Mock 모델을 쓰는 서비스에 요청을 보냅니다. 요청마다 서비스 API 키를 헤더에 넣습니다."""
    monkeypatch.setenv("SERVICE_API_KEY", SERVICE_API_KEY)  # 서버가 .env 대신 이 값을 읽습니다
    # get_classifier 와 get_llm 을 실행하지 않으므로 키가 필요 없습니다
    app.dependency_overrides[get_graph] = get_mock_graph
    with TestClient(app, headers={"X-API-Key": SERVICE_API_KEY}) as test_client:
        yield test_client
    app.dependency_overrides.clear()


# ---------- 로그인한 회원의 헤더 ----------
@pytest.fixture
def hong(client: TestClient) -> dict[str, str]:
    """hong 으로 로그인해 요청에 넣을 헤더를 만듭니다."""
    response = client.post("/login", json={"login_id": "hong", "password": "hong1234"})
    return {"Authorization": f"Bearer {response.json()['token']}"}
