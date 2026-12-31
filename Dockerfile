# Dockerfile: 쇼핑몰 서비스의 이미지를 만드는 순서입니다. docker build 가 위에서 아래로 한 줄씩 실행합니다
# 배우는 것: 파이썬, 패키지, 코드, 실행 명령을 이미지 하나에 담기
# 직접 하기: 패키지 설치, 코드 복사, 실행 명령 적기(TODO 1)

# FROM: 시작할 베이스 이미지입니다. 파이썬 3.12 가 설치된 이미지에서 시작합니다
FROM python:3.12-slim

# COPY --from: 다른 이미지에 있는 파일을 복사합니다. uv 의 공식 이미지에서 uv 만 가져옵니다
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /bin/

# ENV: 이미지에 환경 변수를 정해 둡니다
# UV_NO_DEV: pytest 같은 개발용 패키지를 설치하지 않습니다. UV_NO_CACHE: 내려받은 설치 파일을 이미지에 남기지 않습니다
# PATH: 설치한 프로그램(uvicorn)을 이름만으로 실행하게 합니다
ENV UV_NO_DEV=1 UV_NO_CACHE=1 PATH="/app/.venv/bin:$PATH"

# WORKDIR: 이미지 안의 작업 폴더입니다. 아래 명령은 /app 을 작업 폴더로 씁니다
WORKDIR /app

# COPY 복사할 파일 받을 폴더: 내 폴더의 파일을 이미지로 복사합니다. 거의 바뀌지 않는 패키지 목록을 먼저 복사합니다
COPY pyproject.toml uv.lock ./

# TODO 1-1: 패키지를 설치합니다. 명령은 uv sync --locked 입니다
# 형식: RUN 명령. RUN 은 이미지를 만드는 동안 명령을 실행합니다
RUN uv sync --locked

# TODO 1-2: 이 폴더의 코드를 모두 /app 으로 복사합니다. .dockerignore 에 적은 파일은 빠집니다
# 형식: COPY 복사할 것 받을 폴더. 점(.) 은 지금 폴더입니다
copy . .

# ARG: 이미지를 빌드할 때 받는 값입니다. 5단계에서 GitHub Actions 가 commit 번호를 적어 주고, /version 이 돌려줍니다
ARG GIT_SHA=unknown
ENV GIT_SHA=$GIT_SHA

# USER: 컨테이너에서 명령을 실행할 사용자입니다. 적지 않으면 모든 권한을 가진 관리자 root 로 실행합니다
# 앱에 보안 문제가 생겨도 피해가 커지지 않게, 권한이 적은 사용자 shop 을 만들어 실행합니다
# /app 에서는 상담 대화를 저장하는 var 폴더에만 쓸 수 있게 합니다
RUN useradd --create-home shop && mkdir var && chown shop var
USER shop

# TODO 1-3: 컨테이너를 시작할 때 실행할 명령을 적습니다. 명령은 uvicorn app.main:app --host 0.0.0.0 --port 8000 입니다
# 형식: CMD ["낱말", "낱말", ...]. 띄어쓰기로 나뉜 낱말마다 큰따옴표로 묶습니다
# --host 0.0.0.0: 컨테이너 밖에서 온 요청도 받습니다. 적지 않으면 컨테이너 안에서 보낸 요청만 받습니다
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]