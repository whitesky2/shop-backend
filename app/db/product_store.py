"""데이터 접근 계층: products 테이블을 읽고 고칩니다."""

import logging
from typing import Any

from app.db.connection import Connection

logger = logging.getLogger(__name__)


# ---------- 상품 수와 상품 하나 ----------
def count_products(connection: Connection, category: str) -> int:
    """한 분류의 상품 수를 셉니다."""
    rows = connection.execute("SELECT COUNT(*) AS total FROM products WHERE category = %s", (category,)).fetchall()
    return rows[0]["total"]


def find_product(connection: Connection, product_number: int) -> dict[str, Any] | None:
    """번호로 상품 하나를 찾습니다. 없으면 None 을 돌려줍니다."""
    logger.info("상품 %s번을 찾습니다", product_number)
    return connection.execute("SELECT * FROM products WHERE product_number = %s", (product_number,)).fetchone()


# ---------- 한 분류의 상품 읽기 ----------
def find_products(connection: Connection, category: str, limit: int, offset: int) -> list[dict[str, Any]]:
    """한 분류의 상품을 offset 개 건너뛰고 limit 개까지 읽습니다. API 의 상품 목록과 상담 그래프의 상품 찾기 노드가 함께 씁니다."""
    logger.info("%s 상품을 읽습니다", category)
    return connection.execute(
        "SELECT * FROM products WHERE category = %s ORDER BY product_number LIMIT %s OFFSET %s",
        (category, limit, offset),
    ).fetchall()


# ---------- 재고 고치기 ----------
def decrease_stock(connection: Connection, product_number: int, quantity: int) -> bool:
    """재고가 충분하면 줄이고 True 를, 모자라면 그대로 두고 False 를 돌려줍니다."""
    logger.info("상품 %s번의 재고를 %s개 줄입니다", product_number, quantity)
    # 재고 확인과 줄이기를 SQL 하나로 합니다. 나누면 두 사람이 동시에 주문할 때 재고보다 많이 팔 수 있습니다
    updated = connection.execute(
        "UPDATE products SET stock = stock - %s WHERE product_number = %s AND stock >= %s",
        (quantity, product_number, quantity),
    )
    return updated.rowcount == 1


def increase_stock(connection: Connection, product_number: int, quantity: int) -> None:
    """재고를 늘립니다."""
    logger.info("상품 %s번의 재고를 %s개 늘립니다", product_number, quantity)
    connection.execute("UPDATE products SET stock = stock + %s WHERE product_number = %s", (quantity, product_number))
