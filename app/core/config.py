"""공용: 설정을 한곳에 모읍니다. 키는 저장소 맨 위 .env 에서 읽습니다.

.env 를 찾지 못해도 import 는 됩니다. 이때 키는 None 이고, 환경 변수가 있으면 환경 변수를 씁니다.
"""

from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

SERVICE_DIR = Path(__file__).resolve().parents[2]  # app/core/config.py 에서 두 단계 위인 서비스 폴더
DATA_DIR = SERVICE_DIR / "var"  # 상담 대화 파일을 두는 폴더. 컨테이너에서는 여기에 볼륨을 연결합니다


def find_env_file(start: Path = SERVICE_DIR) -> Path | None:
    """서비스 폴더에서 위로 올라가며 .env 를 찾습니다. 업데이트.py 가 있는 폴더(실습 저장소 맨 위)의 .env 를 먼저 고릅니다."""
    folders = [start, *start.parents]
    for folder in folders:
        if (folder / "업데이트.py").exists() and (folder / ".env").exists():
            return folder / ".env"
    for folder in folders:  # 업데이트.py 가 없는 곳(내 작업 저장소, VM)은 가장 가까운 .env 를 씁니다
        if (folder / ".env").exists():
            return folder / ".env"
    return None


# BaseSettings: 환경 변수와 .env 의 값을 읽어 설정 클래스에 담는 Pydantic 의 클래스입니다
# SecretStr: 출력하면 값 대신 별표가 나오는 글자 형식입니다. 키가 로그에 그대로 남지 않게 합니다
class Settings(BaseSettings):
    """서비스 설정입니다. 이름이 같은 환경 변수나 .env 줄(대문자)이 있으면 그 값을 씁니다."""

    model_config = SettingsConfigDict(
        env_file=find_env_file(),  # find_env_file 이 찾은 .env(실습 저장소에서는 맨 위의 것)
        env_file_encoding="utf-8",
        extra="ignore",  # .env 에 이 설정에 없는 키(다른 수업의 키)가 있어도 멈추지 않습니다
        env_ignore_empty=True,  # 값이 빈 줄(SERVICE_API_KEY= 같은 줄)은 없는 것으로 봅니다
    )

    upstage_api_key: SecretStr | None = None  # UPSTAGE_API_KEY. 출력하면 ********** 로 가려집니다
    timely_api_key: SecretStr | None = None  # TIMELY_API_KEY. 질문 유형을 고르는 Jev 의 키
    answer_model: str = "solar-mini-4-5"  # ANSWER_MODEL. 답을 만드는 Solar 모델
    service_api_key: SecretStr | None = None  # SERVICE_API_KEY. 상담과 관리자 요청에 필요한 서비스 API 키
    # DATABASE_URL. PostgreSQL 의 주소. postgresql://사용자:비밀번호@컨테이너이름:포트/DB이름
    database_url: SecretStr | None = None
    checkpoint_path: Path = DATA_DIR / "checkpoint.db"  # CHECKPOINT_PATH. 상담 대화를 저장하는 파일
    git_sha: str = "unknown"  # GIT_SHA. 이미지를 만든 commit. 이미지를 빌드할 때 담습니다
    deployed_at: str = "unknown"  # DEPLOYED_AT. 배포한 시각. 배포 job 이 환경 변수로 넘깁니다
