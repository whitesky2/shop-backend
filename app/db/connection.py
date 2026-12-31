"""데이터 접근 계층: 쇼핑몰의 PostgreSQL DB 에 연결합니다.

shop.sql 에는 테이블 네 개와 샘플 데이터가 들어 있습니다.
- users: 회원 5명. user_number, login_id, password_hash, name, role(customer 또는 admin)
- sessions: 발급한 로그인 토큰. token, user_number, created_at
- products: 상품 60개. product_number, name, category, image_file, stock(재고)
- orders: 주문. order_number, user_number, product_number, quantity, status(주문 또는 취소), created_at
"""

import logging
from pathlib import Path
from typing import Any

import psycopg
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

logger = logging.getLogger(__name__)
SAMPLE_SQL_PATH = Path(__file__).with_name("shop.sql")  # 테이블과 샘플 데이터를 만드는 SQL

# psycopg: 파이썬에서 PostgreSQL 에 연결하는 패키지입니다
Connection = psycopg.Connection[dict[str, Any]]  # DB 연결의 타입. 읽은 행은 딕셔너리로 나옵니다
Pool = ConnectionPool[Connection]  # 연결 풀의 타입


# ---------- 설명: 연결 풀 ----------
# 연결 풀: DB 연결을 미리 열어 두고 요청마다 빌려 쓰는 것입니다. 다 쓴 연결은 닫지 않고 돌려받아 다음 요청이 씁니다
# DB 가 다른 컨테이너에 있으면 연결을 여는 데 시간이 걸리므로, 요청마다 새로 열지 않습니다
def open_pool(database_url: str) -> Pool:
    """DB 연결 풀을 만듭니다. 동시에 10개까지 빌려줍니다."""
    # autocommit: SQL 하나가 끝날 때마다 저장합니다. 여러 SQL 을 묶을 때는 connection.transaction() 을 씁니다
    return ConnectionPool(
        database_url,
        min_size=1,
        max_size=10,
        open=False,  # with 로 열 때 연결을 시작합니다
        check=ConnectionPool.check_connection,  # 빌려주기 전에 끊긴 연결인지 확인합니다. DB 가 다시 켜진 뒤에도 쓸 수 있습니다
        kwargs={"autocommit": True, "row_factory": dict_row},
    )


def prepare_database(connection: Connection) -> None:
    """앱이 켜질 때 한 번 실행합니다. 테이블이 없으면 만들고 샘플 데이터를 넣으며, 있으면 이어서 씁니다."""
    if connection.execute("SELECT 1 FROM pg_tables WHERE tablename = 'users'").fetchone():
        logger.info("저장된 DB 를 이어서 씁니다")
        return
    logger.info("테이블이 없어 샘플 데이터를 넣습니다")
    with connection.transaction():
        connection.execute(SAMPLE_SQL_PATH.read_text(encoding="utf-8"))
