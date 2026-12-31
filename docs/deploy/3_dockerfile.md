# 3단계 쇼핑몰 이미지 만들기

파일: `Dockerfile`, `.dockerignore`

이 단계를 마치면 쇼핑몰의 코드와 파이썬, 패키지를 담은 이미지를 VM 에서 만들 수 있습니다.

## 01. 쇼핑몰의 Dockerfile

2단계에서는 nginx 이미지에 웹 페이지만 더했습니다. 쇼핑몰은 파이썬 이미지에서 시작해 패키지를 설치하고 코드를 더합니다.

| 순서 | 쇼핑몰의 `Dockerfile` 이 하는 일 | 명령 |
|---|---|---|
| 1 | 파이썬 3.12 가 설치된 이미지에서 시작하고 uv 가져오기 | `FROM`, `COPY --from` |
| 2 | 패키지 목록 `pyproject.toml`, `uv.lock` 복사 | `COPY` |
| 3 | 패키지 설치 | `RUN`(TODO 1-1) |
| 4 | 코드 복사 | `COPY`(TODO 1-2) |
| 5 | 이미지로 빌드한 코드의 commit 번호 담기 | `ARG`, `ENV` |
| 6 | 일반 사용자 `shop` 을 만들고, 앱을 그 사용자로 실행하기 | `RUN`, `USER` |
| 7 | 컨테이너를 시작할 때 실행할 명령 적기 | `CMD`(TODO 1-3) |

Docker 는 명령마다 결과를 저장해 두고, 다시 빌드할 때는 명령이나 복사할 파일이 바뀐 곳부터 아래의 명령을 모두 새로 실행합니다. 이렇게 저장해 둔 결과를 **빌드 캐시**라고 합니다. 패키지 목록을 코드보다 먼저 복사하면, 코드만 고쳤을 때 패키지를 다시 설치하지 않습니다.

사용자를 정하지 않으면 컨테이너의 명령은 관리자 `root` 로 실행됩니다. 앱에 보안 문제가 생겨도 이미지 안의 코드와 프로그램을 바꾸지 못하도록, 데이터를 저장하는 `var` 폴더에만 쓸 수 있는 일반 사용자로 실행합니다.

`.dockerignore` 에 적은 파일은 이미지에 들어가지 않습니다. API 키가 든 `.env` 와 실행에 필요 없는 `tests`, `docs` 가 적혀 있습니다.

## 02. 직접 하기

- [ ] TODO 1-1 ~ 1-3: `Dockerfile` 에 패키지 설치, 코드 복사, 실행 명령 적기
- [ ] 브랜치 `container` 에 commit 하고 push 하기

  **내 컴퓨터**

  ```bash
  git add Dockerfile
  git commit -m "Dockerfile 작성"
  git push -u origin container
  ```

  Git 명령의 뜻은 `README.md` 02절의 표에 있습니다.

PR 은 4단계에서 엽니다. 먼저 VM 에서 이 브랜치의 코드로 이미지가 만들어지는지 확인합니다.

## 03. VM 에서 코드 받기

- [ ] 브랜치 `container` 의 코드 받기. `사용자이름` 은 내 GitHub 사용자 이름입니다

  **VM**

  ```bash
  # 홈 폴더로 이동합니다
  cd ~
  # GitHub 의 저장소를 받습니다. -b container: 받을 브랜치
  git clone -b container https://github.com/사용자이름/shop-backend.git
  # 받은 폴더로 이동합니다
  cd shop-backend
  ```

이제부터 **VM** 의 명령은 `~/shop-backend` 폴더에서 실행합니다. VM 에 다시 접속했으면 `cd ~/shop-backend` 를 먼저 실행합니다.

## 04. 이미지 빌드하고 살펴보기

- [ ] 이미지를 빌드하고 크기 보기. 처음 빌드는 1분쯤 걸립니다

  **VM**

  ```bash
  # 이 폴더의 Dockerfile 로 이미지 shop 을 만듭니다
  docker build -t shop .
  # 이미지 shop 의 크기를 봅니다
  docker images shop
  ```

- [ ] 이미지 안의 파이썬 버전과 `/app` 폴더의 파일 보기. 파이썬은 3.12 이고, `.env`, `tests`, `docs` 는 없어야 합니다.

  **VM**

  ```bash
  # 컨테이너를 실행해, 이미지의 CMD 대신 끝에 적은 명령을 실행합니다. --rm: 명령이 끝나면 컨테이너를 지웁니다
  docker run --rm shop python --version
  # ls -a: 폴더의 파일을 모두 봅니다. 점(.)으로 시작하는 파일도 나옵니다
  docker run --rm shop ls -a
  ```

- [ ] 앱을 실행하는 사용자가 `shop` 인지 보기. 이어서 코드가 있는 `/app` 폴더에 파일을 만들려고 하면 `Permission denied` 가 나와야 합니다

  **VM**

  ```bash
  # 컨테이너 안에서 명령을 실행하는 사용자의 이름을 출력합니다
  docker run --rm shop whoami
  # /app 폴더에 빈 파일 test.txt 를 만들어 봅니다
  docker run --rm shop touch test.txt
  ```

쇼핑몰은 PostgreSQL 이 있어야 켜집니다. 4단계에서 PostgreSQL 과 nginx 컨테이너를 더해 함께 실행합니다.

## 05. 코드만 바꿔 다시 빌드하기

- [ ] 코드에 한 줄을 더하고 다시 빌드한 뒤, 코드를 되돌리기

  **VM**

  ```bash
  # app/main.py 의 끝에 주석 한 줄을 더합니다
  echo "# 빌드 캐시 확인" >> app/main.py
  # 바뀐 코드로 이미지를 다시 만듭니다
  docker build -t shop .
  # 더한 줄을 지우고 원래 코드로 되돌립니다
  git restore app/main.py
  ```

- [ ] 패키지를 설치하는 `RUN` 줄 앞에 `CACHED` 가 붙었는지 보기. 저장해 둔 결과를 써서 몇 초 만에 끝납니다

## 06. 안 될 때

`Dockerfile` 이 틀렸으면 내 컴퓨터에서 고쳐 commit 하고 push 한 뒤, VM 에서 다시 받아 빌드합니다.

**VM**

```bash
# GitHub 의 새 코드를 받습니다
git pull
# 이미지를 다시 만듭니다
docker build -t shop .
```

| 보이는 것 | 확인할 곳 |
|---|---|
| `docker build` 가 `uv sync` 줄에서 멈추고 `The lockfile at` 이 보임 | `shop-backend` 의 `pyproject.toml` 과 `uv.lock` 이 오늘 실습 폴더의 파일과 같은지 |
| `ls -a` 결과에 `app` 폴더가 없음 | TODO 1-2 의 코드 복사 |
| `ls -a` 결과에 `.venv` 가 없음 | TODO 1-1 의 패키지 설치 |
| `docker run --rm shop python --version` 이 다른 버전을 출력함 | `FROM` 줄 |
