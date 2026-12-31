"""주문 API 의 테스트입니다. 1번 상품의 재고는 conftest.py 의 shop_db 에서 4개로 정해 두었습니다."""

import pytest
from fastapi.testclient import TestClient

from app.db.connection import Connection


def read_stock(shop_db: Connection) -> int:
    """1번 상품의 재고를 읽습니다."""
    return shop_db.execute("SELECT stock FROM products WHERE product_number = 1").fetchall()[0]["stock"]


# ---------- 로그인하지 않은 주문 ----------
def test_order_without_login(client: TestClient, shop_db: Connection) -> None:
    """로그인하지 않으면 401 이고 재고도 그대로입니다."""
    response = client.post("/orders", json={"product_number": 1, "quantity": 1})
    assert response.status_code == 401
    assert read_stock(shop_db) == 4


# ---------- 로그인했지만 잘못된 주문 ----------
@pytest.mark.parametrize(("product_number", "quantity", "status_code"), [(999, 1, 404), (1, 0, 422), (1, 11, 422)])
def test_bad_order(
    client: TestClient, hong: dict[str, str], product_number: int, quantity: int, status_code: int
) -> None:
    """없는 상품은 404, 1개보다 적거나 10개보다 많은 주문은 422 입니다."""
    response = client.post("/orders", json={"product_number": product_number, "quantity": quantity}, headers=hong)
    assert response.status_code == status_code


# ---------- 재고의 경계값 ----------
@pytest.mark.parametrize(("quantity", "status_code", "left"), [(3, 200, 1), (4, 200, 0), (5, 409, 4)])
def test_order_stock(
    client: TestClient, shop_db: Connection, hong: dict[str, str], quantity: int, status_code: int, left: int
) -> None:
    """재고가 4개인 상품을 3개나 4개 주문하면 200 이고 재고가 줄어듭니다. 5개 주문하면 409 이고 재고가 그대로입니다."""
    response = client.post("/orders", json={"product_number": 1, "quantity": quantity}, headers=hong)
    assert response.status_code == status_code
    assert read_stock(shop_db) == left


# ---------- 주문 취소 ----------
def test_cancel_returns_stock(client: TestClient, shop_db: Connection, hong: dict[str, str]) -> None:
    """주문을 취소하면 재고가 주문하기 전으로 돌아옵니다."""
    order = client.post("/orders", json={"product_number": 1, "quantity": 1}, headers=hong).json()
    assert read_stock(shop_db) == 3
    response = client.post(f"/orders/{order['order_number']}/cancel", headers=hong)
    assert response.status_code == 200
    assert read_stock(shop_db) == 4
