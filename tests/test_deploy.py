"""배포에 필요한 기능의 테스트입니다. 배포 버전과, 다시 배포해도 남아야 하는 DB 를 확인합니다."""

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.db.connection import Connection, prepare_database


def test_version(client: TestClient) -> None:
    """받은 값이 없으면 unknown 을 돌려줍니다."""
    assert client.get("/version").json() == {"git_sha": "unknown", "deployed_at": "unknown"}


def test_version_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """이미지에 담은 commit 과 배포 job 이 전달한 시각을 환경 변수에서 읽습니다."""
    monkeypatch.setenv("GIT_SHA", "3f2a91c")
    monkeypatch.setenv("DEPLOYED_AT", "2026-12-31 14:20:05")
    settings = Settings()
    assert (settings.git_sha, settings.deployed_at) == ("3f2a91c", "2026-12-31 14:20:05")


def test_prepare_database(shop_db: Connection) -> None:
    """이미 테이블이 있으면 샘플 데이터를 다시 넣지 않고, 바뀐 내용을 그대로 둡니다."""
    shop_db.execute("UPDATE products SET stock = 77 WHERE product_number = 1")
    prepare_database(shop_db)  # 다시 배포해 앱이 켜질 때
    assert shop_db.execute("SELECT stock FROM products WHERE product_number = 1").fetchone() == {"stock": 77}


def test_new_order_number(client: TestClient, hong: dict[str, str]) -> None:
    """샘플 주문이 다섯 건이므로 새 주문은 6번입니다."""
    response = client.post("/orders", json={"product_number": 1, "quantity": 1}, headers=hong)
    assert response.json()["order_number"] == 6
