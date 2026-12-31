"""쇼핑몰 API 서비스의 시작 파일입니다.

계층: 하는 일이 같은 코드끼리 폴더로 나눈 것입니다. 코드를 고칠 때 볼 곳이 분명해집니다.
- API 계층(app/api/): 요청을 받아 로그인과 형식을 확인하고, 결과를 상태 코드와 응답으로 바꿉니다
- 서비스 계층(app/services/): 회원 가입, 쪽수 계산, 주문 같은 업무 규칙을 처리합니다
- 에이전트 계층(app/agents/): 상담 그래프가 질문 유형에 맞는 노드를 지나며 답을 만듭니다
- 데이터 접근 계층(app/db/): SQL 을 실행합니다. SQL 은 이 폴더에만 있습니다

실행: VM 에서 docker compose up -d --build. PostgreSQL 이 있어야 하므로 compose.yaml 로 함께 켭니다
자동 문서: http://고정외부IP/docs
"""

import logging

from fastapi import Depends, FastAPI
from fastapi.staticfiles import StaticFiles

from app.api import admin, auth, chat, health, orders, products, version
from app.api.deps import require_service_api_key
from app.core.config import DATA_DIR, SERVICE_DIR

# 로그: 서버가 실행하면서 남기는 기록입니다. 모듈 이름을 함께 남겨 어느 계층의 코드가 실행됐는지 봅니다
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s: %(message)s", datefmt="%H:%M:%S")

DATA_DIR.mkdir(exist_ok=True)  # 상담 대화 파일을 둘 폴더가 없으면 만듭니다

app = FastAPI(title="온라인 쇼핑몰")
app.include_router(health.router)  # GET /health
app.include_router(version.router)  # GET /version
app.include_router(auth.router)  # POST /signup, POST /login, GET /me
app.include_router(products.router)  # GET /products
app.include_router(orders.router)  # GET /orders, POST /orders, POST /orders/{order_number}/cancel

# dependencies: 라우터에 붙인 의존성은 그 라우터의 모든 요청에서 먼저 실행됩니다. 여기서 401 로 답하면 뒤의 코드는 실행되지 않습니다
# 관리자: 샘플 관리자 계정이 공개 저장소에 있으므로 서비스 API 키도 확인합니다. POST /admin/products/{product_number}/stock
app.include_router(admin.router, dependencies=[Depends(require_service_api_key)])
# 상담: 모델을 호출할 때마다 비용이 들므로 서비스 API 키도 확인합니다. POST /chat, POST /chat/stream
app.include_router(chat.router, dependencies=[Depends(require_service_api_key)])

app.mount("/images", StaticFiles(directory=SERVICE_DIR / "images"))  # 상품 사진
