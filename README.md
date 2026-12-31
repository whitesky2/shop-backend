# 19일차 실습 쇼핑몰 배포와 CD

어제까지 만든 쇼핑몰의 백엔드를 새 저장소 `shop-backend` 에 올리고, nginx, 앱, PostgreSQL 세 컨테이너로 구글 클라우드의 VM 에 배포합니다. 5단계를 마치면 PR 을 main 에 병합할 때마다 GitHub Actions 가 코드를 검사하고, 이미지를 만들어 GHCR 에 올리고, VM 에 배포합니다. 6단계에서는 Next.js 화면을 Vercel 에 배포해 이 서비스에 연결합니다.

<img src="docs/deploy/images/cd_flow.webp" width="720" alt="PR 에서는 check 만 실행하고, main 에 병합하면 check, image, deploy 가 차례로 실행됨. image 는 이미지를 빌드해 GHCR 에 올리고, deploy 는 VM 이 GHCR 에서 이미지를 받아 실행하게 함">

## 01. 어제 코드에 더하거나 바꾼 파일

| 파일 | 하는 일 | TODO |
|---|---|---|
| `Dockerfile` | 쇼핑몰 이미지를 만드는 순서 | TODO 1 |
| `.dockerignore` | 이미지에 넣지 않을 파일의 목록 | - |
| `pyproject.toml`, `uv.lock` | 패키지 목록. PostgreSQL 에 연결하는 `psycopg` 를 더함 | - |
| `.env.example` | 환경 파일의 예시. 실제 값은 저장소에 올리지 않는 `.env` 에 적음 | - |
| `compose.yaml` | 세 컨테이너(nginx, app, db)를 실행하는 설정 | TODO 2-1 ~ 2-3 |
| `nginx.conf` | nginx 가 요청을 앱에 전달하는 설정 | TODO 2-4 |
| `.github/workflows/ci.yml` | 어제 만든 검사 job `check` 아래에 이미지 job 과 배포 job 을 더함 | TODO 3 |
| `app/db/`, `app/core/deps.py` | SQLite 대신 PostgreSQL 에 연결 | - |
| `app/db/shop.sql` | 테이블과 샘플 데이터 | - |
| `app/api/deps.py`, `app/main.py` | 상담과 관리자 요청의 서비스 API 키 확인 | - |
| `app/api/version.py` | 배포한 commit 과 시각을 알려 주는 API | - |
| `tests/` | 어제의 테스트에 서비스 API 키, DB 준비, 배포 버전의 테스트를 더함 | - |
| `vm-startup.sh` | VM 이 처음 켜질 때 Docker 를 설치하는 스크립트 | - |

## 02. 시작하기

오늘 실습은 새 저장소 `shop-backend` 에서 합니다. 오늘 폴더에는 어제의 코드, 테스트, CI 워크플로가 모두 들어 있습니다. 어제의 `shop-ci` 저장소는 고치지 않습니다.

- [ ] 새 자료를 받고, 실습 폴더를 복사해 `shop-backend` 폴더 만들기

  ```bash
  cd ~/sesac/sesac-step3-practice
  uv run 업데이트.py
  uv run 복사.py shop-backend
  ```

  `업데이트.py` 는 새 자료를 받고, `복사.py` 는 실습 폴더를 `shop-backend` 라는 이름으로 복사합니다. 새 폴더는 `sesac` 폴더 안에 생깁니다. 패키지 목록과 `.env` 도 들어 있습니다. `.env` 에는 실습 저장소의 `.env` 에 있는 API 키가 복사돼 있고, `.gitignore` 에 적혀 있어 GitHub 에 올라가지 않습니다.

  Windows 에서는 PowerShell 터미널을 씁니다. 줄 앞이 `PS` 로 시작하지 않으면, 터미널 오른쪽 위의 `+` 옆 화살표를 눌러 **PowerShell** 을 고릅니다.

- [ ] VS Code 에서 `shop-backend` 폴더를 열고 새 터미널에서 패키지 설치하기. 내 컴퓨터에서 실행하는 명령은 모두 이 폴더에서 실행합니다

  ```bash
  uv sync
  ```

  `uv sync` 는 `uv.lock` 에 적힌 패키지를 이 폴더의 `.venv` 에 설치합니다.

- [ ] GitHub 에서 `shop-backend` 저장소를 README 없이 빈 채로 만들기. **Public** 으로 만듭니다
- [ ] 코드 올리기. `사용자이름` 은 내 GitHub 사용자 이름입니다

  ```bash
  git init
  git branch -M main
  git remote add origin https://github.com/whitesky2/shop-backend.git
  git add .
  git commit -m "쇼핑몰 백엔드"
  git push -u origin main
  ```

  | Git 명령 | 하는 일 |
  |---|---|
  | `git init` | 이 폴더에서 Git 기록을 시작 |
  | `git branch -M main` | 브랜치 이름을 `main` 으로 정함 |
  | `git remote add origin 주소` | GitHub 저장소의 주소를 `origin` 이라는 이름으로 등록 |
  | `git add .`, `git commit -m "설명"` | 바뀐 파일을 모두 담고, 설명을 붙여 기록 |
  | `git push -u origin 브랜치` | 브랜치를 GitHub 에 올림. `-u` 를 한 번 쓴 브랜치는 다음부터 `git push` 만 입력 |
  | `git switch main`, `git pull` | main 브랜치로 옮기고, GitHub 의 새 코드를 받음 |
  | `git switch -c 브랜치` | 새 브랜치를 만들어 옮김 |

- [ ] 저장소의 **Actions** 탭에서 `check` 가 통과하는지 보기. `image` 와 `deploy` 는 5단계에서 완성하므로 아직 실행되지 않습니다
- [ ] 프리 커밋을 적용하고, 오늘 쓸 브랜치 만들기

  ```bash
  uvx pre-commit install
  git switch -c container
  ```

  `uvx pre-commit install` 을 한 번 실행하면 commit 할 때마다 검사가 자동으로 실행됩니다.

- [ ] (선택) 어제처럼 main 보호 규칙 만들기(실습 저장소의 `내작업/day18_CI/day18_02_shop_ci/docs/4_rulesets.md` 01절)

SQLite 파일 `shop.db` 와 Streamlit 화면 `front/` 는 오늘 폴더에 없습니다. DB 는 PostgreSQL 로 바꿨고, 화면은 6단계에서 Next.js 로 만듭니다.

## 03. 실습 순서

| 단계 | 하는 일 | 교재 | TODO |
|---|---|---|---|
| 1 | SSH 키와 VM 을 만들고 VS Code 의 터미널에서 VM 에 접속하기 | [1단계](docs/deploy/1_vm.md) | - |
| 2 | nginx 이미지로 웹 서버를 실행하며 Docker 와 Compose 익히기 | [2단계](docs/deploy/2_docker_basics.md) | - |
| 3 | Dockerfile 을 채워 쇼핑몰 이미지 만들기 | [3단계](docs/deploy/3_dockerfile.md) | 1 |
| 4 | nginx, 앱, PostgreSQL 을 Compose 로 함께 실행하고 배포 주소로 접속하기 | [4단계](docs/deploy/4_compose.md) | 2 |
| 5 | main 에 병합하면 이미지를 GHCR 에 올리고 VM 에 자동으로 배포하기 | [5단계](docs/deploy/5_ghcr_cd.md) | 3 |
| 6 | Next.js 화면을 내 컴퓨터에서 실행하고, Vercel 에 배포해 백엔드에 연결하기 | 실습 저장소의 `day19_Docker_CD/day19_02_shop_front/README.md` | 4 |

명령을 실행하는 곳은 둘입니다. 교재의 명령 위에 **내 컴퓨터** 또는 **VM** 이라고 적었습니다.

| 표시 | 실행하는 곳 |
|---|---|
| **내 컴퓨터** | VS Code 에서 연 `shop-backend` 폴더의 터미널. 코드를 고치고 GitHub 에 올림 |
| **VM** | VS Code 에서 터미널을 하나 더 열고 `ssh` 로 VM 에 접속한 터미널. `docker` 명령으로 컨테이너를 실행함 |

## 04. 확인할 것

- [ ] 브라우저에서 `http://고정외부IP/docs` 가 열립니다
- [ ] 서비스 API 키 없이 보낸 상담 요청은 로그인했어도 401 이고, 서비스 API 키를 넣으면 답이 옵니다
- [ ] 컨테이너를 지우고 다시 만들어도 주문과 상담 대화가 남아 있습니다
- [ ] PR 에서는 `check` 만 실행되고, main 에 병합하면 `image` 와 `deploy` 까지 실행됩니다
- [ ] `/version` 의 `git_sha` 가 main 의 마지막 commit 과 같습니다
- [ ] 내 컴퓨터와 Vercel 에서 실행한 화면 모두 로그인, 주문, 상담이 됩니다

VM 은 켜져 있는 동안 요금이 나옵니다. 과제 채점이 끝난 뒤 쓰지 않을 때는 [VM 준비](https://sookmyung-sesac-ai-classroom.vercel.app/docs/guide-vm-setup) 문서의 순서대로 중지합니다.

## 데이터 출처

상품과 사진은 어제와 같은 [Amazon Berkeley Objects](https://amazon-berkeley-objects.s3.amazonaws.com/index.html)(Amazon.com 제공, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/))입니다. 상품 이름은 짧은 한국어로 고쳤고, 재고와 회원, 주문은 연습용 샘플 데이터입니다.
