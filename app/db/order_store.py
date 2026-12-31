"""데이터 접근 계층: orders 테이블에 저장하고 읽습니다."""

import logging
from typing import Any

from app.db.connection import Connection

logger = logging.getLogger(__name__)

# 주문에는 상품 번호만 있어 products 테이블과 JOIN 해 상품 이름을 함께 읽습니다
# to_char: 시각을 정해 둔 형식의 글자로 바꾸는 PostgreSQL 의 함수입니다
SELECT_ORDER = """SELECT order_number, products.name AS product_name, quantity, status,
to_char(created_at AT TIME ZONE 'Asia/Seoul', 'YYYY-MM-DD HH24:MI:SS') AS created_at
FROM orders JOIN products ON products.product_number = orders.product_number"""


# ---------- 주문 저장하기 ----------
# RETURNING: INSERT 나 UPDATE 로 저장한 행의 값을 바로 돌려받는 SQL 문법입니다
def add_order(connection: Connection, user_number: int, product_number: int, quantity: int) -> dict[str, Any]:
    """주문 한 건을 저장하고, 저장한 주문을 돌려줍니다."""
    logger.info("주문을 저장합니다")
    added = connection.execute(
        "INSERT INTO orders (user_number, product_number, quantity) VALUES (%s, %s, %s) RETURNING order_number",
        (user_number, product_number, quantity),
    ).fetchall()[0]
    return connection.execute(f"{SELECT_ORDER} WHERE order_number = %s", (added["order_number"],)).fetchall()[0]


# ---------- 주문 읽기 ----------
def find_orders(connection: Connection, user_number: int) -> list[dict[str, Any]]:
    """회원 한 명의 주문을 최근 것부터 읽습니다."""
    logger.info("주문 목록을 읽습니다")
    return connection.execute(
        f"{SELECT_ORDER} WHERE user_number = %s ORDER BY order_number DESC", (user_number,)
    ).fetchall()


# ---------- 주문 상태를 취소로 바꾸기 ----------
# UPDATE 에 RETURNING 을 붙이면 바꾼 행의 값을 돌려받습니다. 바꾼 행이 없으면 fetchone 의 결과가 None 입니다
def cancel_order(connection: Connection, user_number: int, order_number: int) -> dict[str, Any] | None:
    """내 주문의 상태를 취소로 바꾸고 상품 번호와 수량을 돌려줍니다. 내 주문이 아니거나 이미 취소했으면 None 을 돌려줍니다."""
    logger.info("주문 %s번의 상태를 취소로 바꿉니다", order_number)
    return connection.execute(
        "UPDATE orders SET status = '취소' WHERE user_number = %s AND order_number = %s AND status = '주문' RETURNING product_number, quantity",
        (user_number, order_number),
    ).fetchone()
