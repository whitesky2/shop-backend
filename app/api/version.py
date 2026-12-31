"""API 계층: 배포된 코드의 버전을 알려 주는 엔드포인트입니다."""

from fastapi import APIRouter

from app.api.schemas import Version
from app.core.deps import SettingsDep

router = APIRouter(tags=["version"])


# ---------- 배포 버전 확인 ----------
# 요청 예: GET /version
# 응답 예: {"git_sha": "3f2a91c…", "deployed_at": "2026-12-31 14:20:05"}
# git_sha 가 main 의 마지막 commit 과 같으면, 방금 병합한 코드가 배포된 것입니다
@router.get("/version")
def version(settings: SettingsDep) -> Version:
    """배포한 commit 과 배포한 시각을 돌려줍니다. 받은 값이 없으면 unknown 입니다."""
    return Version(git_sha=settings.git_sha, deployed_at=settings.deployed_at)
