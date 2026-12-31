# 4단계 nginx, 앱, PostgreSQL 함께 실행하기

파일: `compose.yaml`, `nginx.conf`

이 단계를 마치면 세 컨테이너로 쇼핑몰을 실행해 인터넷에서 접속할 수 있고, 컨테이너를 새로 만들어도 주문이 남습니다.

## 01. 세 컨테이너의 구조

<img src="images/three_containers.webp" width="720" alt="브라우저의 요청을 VM 의 80번 포트에서 nginx 가 받아 app 의 8000번 포트에 전달하고, app 이 db 의 5432번 포트로 PostgreSQL 에 접속하는 그림. 주문은 볼륨 shop-db 에, 상담 대화는 볼륨 shop-data 에 저장함">

| 컨테이너 | 이미지 | 하는 일 | 인터넷에서 접속 |
|---|---|---|---|
| `nginx` | `nginx:alpine` | 요청을 받아 `app` 에 전달 | 80 번 포트 |
| `app` | 3단계의 `Dockerfile` 로 만든 이미지 | 상품, 주문, 상담 API | 안 됨 |
| `db` | `postgres:17-alpine` | 회원, 상품, 주문 저장 | 안 됨 |

`nginx` 와 PostgreSQL 은 Docker Hub 의 이미지를 받아 그대로 쓰고, `app` 만 직접 만듭니다. Compose 로 실행한 컨테이너끼리는 `http://app:8000`, `db:5432` 처럼 서비스 이름으로 접속합니다.

### nginx 를 앞에 두는 이유

- **인터넷에 여는 포트가 하나입니다.** 사용자는 80 번 포트의 nginx 에만 접속하고, 앱과 DB 에는 직접 접속할 수 없습니다
- **뒤의 앱을 새 컨테이너로 바꿔도 사용자가 접속하는 주소는 그대로입니다.** 사용자는 nginx 의 주소만 압니다
- **HTTPS 를 한곳에서 처리합니다.** 인증서를 nginx 에만 두면 됩니다. 오늘은 HTTP 만 씁니다

이렇게 앞에서 요청을 받아 뒤의 서비스에 전달하는 서버를 **리버스 프록시**라고 합니다.

## 02. DB 를 PostgreSQL 로 바꾸기

SQLite 는 앱이 파일 하나를 직접 읽고 쓰는 DB 입니다. **PostgreSQL** 은 따로 실행되어 여러 앱의 요청을 받는 DB 서버라, 앱 컨테이너가 여러 개여도 같은 데이터를 씁니다. 바꾼 코드는 오늘 폴더에 들어 있습니다.

| 바뀐 것 | 어제(SQLite) | 오늘(PostgreSQL) |
|---|---|---|
| 접속하는 곳 | 파일 `shop.db` | 환경 변수 `DATABASE_URL` 의 주소 |
| 연결 | 요청마다 새로 엶 | 앱이 켜질 때 만든 연결 풀에서 연결을 빌림(`app/core/deps.py`) |
| SQL 에 값을 넣는 자리 | `?` | `%s` |
| 새 주문의 번호 | `lastrowid` | `RETURNING order_number` |
| 샘플 데이터 | `shop.db` 를 복사 | 테이블이 없으면 `app/db/shop.sql` 실행 |

SQL 은 데이터 접근 계층(`app/db/`)에만 있어, 상품과 주문의 엔드포인트는 고치지 않았습니다.

## 03. 직접 하기

`compose.yaml` 과 `nginx.conf` 를 위에서부터 읽으며 TODO 를 번호대로 채웁니다.

- [ ] TODO 2-1: `nginx` 에 포트 연결하기
- [ ] TODO 2-2: `app` 의 이미지 이름에 내 GitHub 사용자 이름 적기. 대문자가 있으면 소문자로 바꿉니다
- [ ] TODO 2-3: `db` 에 볼륨 연결하기. **볼륨**은 컨테이너를 지워도 남는 저장 공간입니다
- [ ] TODO 2-4: `nginx.conf` 에 요청을 전달할 주소 적기
- [ ] 브랜치 `container` 에 올리기

  **내 컴퓨터**

  ```bash
  git add compose.yaml nginx.conf
  git commit -m "Compose 와 nginx 설정 작성"
  git push
  ```

## 04. 환경 파일 만들기

`.env.example` 은 필요한 환경 변수의 이름을 알려 주는 예시라 저장소에 올립니다. 실제 값이 든 `.env` 는 `.gitignore` 에 적어 올리지 않으므로 `git pull` 로 받을 수 없습니다. 그래서 내 컴퓨터에서 값을 채우고, SSH 로 파일을 복사하는 명령 `scp` 로 VM 에 보냅니다.

| 줄 | 값 | 쓰는 곳 |
|---|---|---|
| `UPSTAGE_API_KEY`, `TIMELY_API_KEY` | 시작할 때 `복사.py` 가 실습 저장소의 `.env` 에서 복사해 둠 | VM 의 앱 |
| `SERVICE_API_KEY` | 새로 만든 첫 번째 값 | VM 의 앱, 내 컴퓨터의 `requests.http`, 6단계의 Next.js 서버 |
| `DB_PASSWORD` | 새로 만든 두 번째 값 | VM 의 앱과 PostgreSQL |
| `API_URL` | `http://고정외부IP` | 내 컴퓨터의 `requests.http`, 6단계의 Next.js 서버 |

`SERVICE_API_KEY` 는 다른 서비스에서 발급받지 않고 내가 직접 만듭니다. 백엔드와 Next.js 서버에 같은 값을 넣으면, 백엔드는 요청에 담긴 값이 같을 때만 답합니다.

- [ ] `SERVICE_API_KEY` 와 `DB_PASSWORD` 에 쓸 값 두 개 만들기

  **내 컴퓨터**

  ```bash
  uv run python -c "import secrets; print(secrets.token_hex(16)); print(secrets.token_hex(16))"
  ```

  `token_hex(16)` 은 짐작하기 어려운 32자리 값을 만듭니다.

- [ ] VS Code 에서 `shop-backend` 폴더의 `.env` 를 열고, 표를 보며 `SERVICE_API_KEY`, `DB_PASSWORD`, `API_URL` 의 값을 채워 저장하기

- [ ] `.env` 를 VM 의 `~/shop-backend` 폴더로 복사하기. Mac 과 Windows(PowerShell)에서 명령이 같습니다

  **내 컴퓨터**

  ```bash
  scp -i $HOME/.ssh/shop-vm .env student@고정외부IP:shop-backend/.env
  ```

  `-i` 뒤는 개인키 파일, `.env` 는 보낼 파일, 콜론(`:`) 뒤는 VM 에 저장할 위치입니다.

- [ ] 값은 빼고 환경 변수 이름만 출력해 표의 다섯 이름이 모두 있는지 보기

  **VM**

  ```bash
  # 저장소 폴더로 이동합니다
  cd ~/shop-backend
  # .env 에서 줄마다 맨 앞의 이름만 출력합니다. -o: 찾은 부분만 출력
  grep -o '^[A-Z_]*' .env
  ```

`.env` 를 고칠 때는 내 컴퓨터에서 고쳐 `scp` 로 다시 복사하고, VM 에서 `docker compose up -d` 를 실행합니다.

## 05. 실행하기

- [ ] 새 코드를 받아 세 컨테이너 실행하기

  **VM**

  ```bash
  # GitHub 의 새 코드를 받습니다
  git pull
  # 이미지를 다시 빌드하고 nginx, app, db 컨테이너를 실행합니다
  docker compose up -d --build
  # 세 컨테이너의 상태와 포트를 봅니다
  docker compose ps
  ```

- [ ] `nginx`, `app`, `db` 가 모두 `Up` 이고, `PORTS` 에 `0.0.0.0:80` 이 있는 것은 `nginx` 하나인지 보기
- [ ] 20초쯤 뒤 브라우저에서 `http://고정외부IP/docs` 열기
- [ ] 앱의 로그에 `테이블이 없어 샘플 데이터를 넣습니다` 가 있는지 보기

  **VM**

  ```bash
  # 서비스 app 의 로그만 봅니다
  docker compose logs app
  ```

실행한 뒤에 자주 쓰는 명령은 아래와 같습니다.

| 명령 | 하는 일 |
|---|---|
| `docker compose logs app --tail 50` | `app` 의 로그에서 마지막 50줄 보기 |
| `docker compose restart nginx` | `nginx` 만 다시 시작. `nginx.conf` 를 고친 뒤에 씀 |
| `docker compose down` | 컨테이너를 모두 멈추고 지움. 볼륨은 남음 |
| `docker compose down -v` | 볼륨까지 지움. 저장한 주문과 대화도 사라짐 |

## 06. DB 들여다보기

- [ ] `db` 컨테이너 안에서 PostgreSQL 의 명령 도구 `psql` 로 주문 보기. 샘플 주문 다섯 건이 나옵니다

  **VM**

  ```bash
  # db 컨테이너 안에서 psql 을 실행합니다. -U shop: DB 사용자 이름   -c: 실행할 SQL
  docker compose exec db psql -U shop -c "SELECT * FROM orders ORDER BY order_number"
  ```

## 07. 배포 주소로 확인하기

상담 요청을 보낼 때마다 모델 비용이 듭니다. 회원 가입은 누구나 할 수 있어, 로그인만으로는 우리 화면을 거치지 않고 백엔드에 직접 보내는 상담 요청을 막을 수 없습니다. 그래서 **서비스 API 키**도 확인합니다. 서비스 API 키는 우리 백엔드에 요청하는 프로그램이 보내는 비밀 값입니다. 지금은 `requests.http` 가, 6단계부터는 Next.js 서버가 보냅니다. 브라우저에는 보내지 않습니다. `UPSTAGE_API_KEY` 는 우리 앱이 모델을 호출할 때 쓰는 키입니다. 확인하는 코드는 `app/api/deps.py` 의 `require_service_api_key` 이고, `app/main.py` 에서 상담과 관리자 라우터에 붙였습니다.

- [ ] VS Code 에서 `requests.http` 를 열고 위에서부터 차례로 **Send Request** 누르기

  | 요청 | 결과 |
  |---|---|
  | 배포 버전 | 200. `git_sha` 와 `deployed_at` 은 아직 `unknown` 이고, 5단계의 자동 배포부터 값이 나옴 |
  | 로그인했지만 서비스 API 키가 없는 상담 | 401 `서비스 API 키가 필요합니다.` |
  | 서비스 API 키가 맞는 상담 | 200 과 모델의 답 |
  | 서비스 API 키는 맞지만 로그인하지 않은 상담 | 401 `로그인이 필요합니다.` |
  | 주문하기, 내 주문 | 200. 처음 한 주문은 6번으로 저장됨 |

`http` 로 보내는 비밀번호와 토큰은 암호화되지 않습니다. 이 서비스에 가입할 때는 평소 쓰는 비밀번호를 쓰지 않습니다.

## 08. 컨테이너를 지워도 주문과 대화가 남는지 보기

- [ ] 세 컨테이너를 모두 지우고 다시 실행하기

  **VM**

  ```bash
  # 세 컨테이너를 멈추고 지웁니다. 볼륨은 지우지 않습니다
  docker compose down
  # 남아 있는 볼륨의 목록을 봅니다
  docker volume ls
  # 컨테이너를 새로 만들어 실행합니다. 볼륨은 전에 쓰던 것을 다시 연결합니다
  docker compose up -d
  ```

- [ ] 20초쯤 뒤 `requests.http` 에서 **고객 로그인**, **내 주문**, **앞 대화에 이어 묻기** 를 차례로 다시 보내기. 주문이 그대로 있고, 앞에서 추천한 조명을 기억해 답합니다

컨테이너는 모두 새로 만들어졌지만 볼륨 `shop_shop-db` 와 `shop_shop-data` 는 그대로 남아 있습니다.

## 09. main 에 병합하기

- [ ] GitHub 에서 브랜치 `container` 로 PR 을 만들고, 검사 job `check` 가 통과하면 병합하기. `image` 와 `deploy` 는 5단계에서 완성할 때까지 실행되지 않습니다
- [ ] VM 의 코드를 main 으로 바꾸기

  **VM**

  ```bash
  # main 브랜치로 옮기고 새 코드를 받습니다
  git switch main
  git pull
  ```

DB 를 쓰는 테스트는 PostgreSQL 이 있어야 실행됩니다. 내 컴퓨터에서 `uv run pytest` 를 실행하면 이 테스트를 건너뛰고, CI 의 `check` 가 PostgreSQL 컨테이너를 함께 켜서 모두 실행합니다.

## 10. 안 될 때

설정을 고칠 때는 내 컴퓨터에서 고쳐 push 한 뒤, VM 에서 `git pull` 과 `docker compose up -d --build` 를 다시 실행합니다.

| 보이는 것 | 확인할 곳 |
|---|---|
| `invalid reference format` | TODO 2-2. 이미지 이름에 한글이나 대문자가 남아 있는지 |
| `Bind for 0.0.0.0:80 failed: port is already allocated` | 2단계의 컨테이너가 실행 중임. `docker rm -f web` 또는 `~/web` 에서 `docker compose down` |
| `scp` 에서 `No such file or directory` | 명령을 내 컴퓨터의 `shop-backend` 폴더에서 실행했는지, VM 에 `~/shop-backend` 폴더가 있는지 |
| `The "DB_PASSWORD" variable is not set` | `.env` 에 `DB_PASSWORD` 줄이 있는지, `scp` 로 복사했는지 |
| 브라우저에 `404 Not Found` 와 `nginx` 가 보임 | TODO 2-4. `nginx.conf` 를 고친 뒤 `docker compose restart nginx` |
| `502 Bad Gateway` | 앱이 켜지는 중이면 20초 뒤 새로고침. 계속 나오면 `docker compose logs app --tail 50` |
| 앱의 로그에 `password authentication failed`, `PoolTimeout` | DB 를 처음 만든 뒤 `DB_PASSWORD` 를 바꿈. 처음 값으로 되돌리기. 처음 값을 모르면 `docker compose down -v` 로 볼륨까지 지우고 다시 실행. 저장한 주문과 대화도 지워짐 |
| 지우고 다시 실행하면 주문이 사라짐 | TODO 2-3 의 볼륨 |
| 서비스 API 키를 넣었는데 401 `서비스 API 키가 필요합니다.` | `.env` 의 `SERVICE_API_KEY` 를 고친 뒤 `scp` 로 다시 복사하고 VM 에서 `docker compose up -d` 를 실행했는지 |
| 상담이 500 | `docker compose logs app --tail 50` 의 마지막 오류. `401 Unauthorized` 이면 `.env` 의 API 키 |
