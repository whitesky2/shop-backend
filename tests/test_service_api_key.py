"""서비스 API 키의 테스트입니다. hong 으로 로그인한 요청에서 서비스 API 키만 빼거나 틀리게 바꿔 보냅니다."""

import pytest
from fastapi.testclient import TestClient

QUESTION = {"question": "의자를 추천해 줘", "conversation_id": "test"}


@pytest.mark.parametrize("path", ["/chat", "/chat/stream", "/admin/products/1/stock"])
@pytest.mark.parametrize("key", [None, "wrong-key"], ids=["no-key", "wrong-key"])
def test_reject_without_service_api_key(client: TestClient, hong: dict[str, str], path: str, key: str | None) -> None:
    """로그인했어도 서비스 API 키가 없거나 틀리면 401 로 거절합니다."""
    client.headers.pop("X-API-Key")  # client 가 요청마다 넣는 서비스 API 키를 뺍니다
    headers = hong if key is None else {**hong, "X-API-Key": key}
    response = client.post(path, json=QUESTION, headers=headers)
    assert response.status_code == 401
    assert response.json()["detail"] == "서비스 API 키가 필요합니다."  # 로그인하지 않았을 때의 안내와 다릅니다


def test_chat_needs_login_too(client: TestClient) -> None:
    """서비스 API 키가 맞아도 로그인하지 않으면 401 입니다."""
    response = client.post("/chat", json=QUESTION)
    assert response.status_code == 401
    assert response.json()["detail"] == "로그인이 필요합니다."


def test_open_paths(client: TestClient) -> None:
    """상태 확인, 버전, 상품 목록은 서비스 API 키 없이 볼 수 있습니다."""
    client.headers.pop("X-API-Key")
    for path in ["/health", "/version", "/products?category=의자"]:
        assert client.get(path).status_code == 200
