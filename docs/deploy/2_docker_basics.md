# 2단계 Docker 기초

파일: VM 의 `~/web` 폴더에 `index.html`, `Dockerfile`, `compose.yaml` 을 직접 만듭니다

이 단계를 마치면 nginx 이미지를 받아 웹 서버를 실행하고, 내 웹 페이지를 담은 이미지를 만들어 Compose 로 실행할 수 있습니다.

## 01. 이미지와 컨테이너

| 용어 | 뜻 |
|---|---|
| 이미지 | 프로그램과 실행에 필요한 파일을 모두 담은 묶음. 한 번 만들면 내용이 바뀌지 않음 |
| 컨테이너 | 이미지를 실행한 것. 이미지 하나로 여러 개를 실행할 수 있고, VM 의 다른 프로그램과 나뉘어 실행됨 |
| 레지스트리 | 이미지를 올리고 받는 저장소. **Docker Hub** 에는 nginx, PostgreSQL 같은 프로그램의 공식 이미지가 있음 |
| 태그 | 이미지 이름 뒤에 `:` 로 붙여 버전이나 종류를 나타내는 이름. 적지 않으면 `latest` 를 씀 |

**nginx** 는 많이 쓰는 웹 서버 프로그램입니다. 브라우저가 요청한 웹 페이지 파일을 보내 주고, 요청을 다른 프로그램에 전달하기도 합니다. 여기서는 웹 페이지를 보내는 데 쓰고, 4단계에서 쇼핑몰에 요청을 전달하는 데 씁니다.

## 02. 이미지를 받아 웹 서버 실행하기

- [ ] nginx 이미지를 받고 컨테이너로 실행하기

  **VM**

  ```bash
  # Docker Hub 에서 nginx 이미지를 받습니다
  docker pull nginx:alpine
  # VM 에 있는 이미지의 목록을 봅니다
  docker images
  # 이미지로 컨테이너 web 을 만들어 실행합니다. 옵션의 뜻은 아래 표에 있습니다
  docker run -d --name web -p 80:80 nginx:alpine
  # 실행 중인 컨테이너의 목록을 봅니다
  docker ps
  ```

- [ ] 브라우저에서 `http://고정외부IP` 에 접속해 `Welcome to nginx!` 가 나오는지 보기. 주소는 `https` 가 아니라 `http` 입니다

VM 에 nginx 를 설치하지 않고, nginx 가 담긴 이미지를 받아 컨테이너로 실행했습니다.

| `docker run` 의 옵션 | 뜻 |
|---|---|
| `-d` | 터미널을 차지하지 않고 뒤에서 실행 |
| `--name web` | 컨테이너의 이름 |
| `-p 80:80` | VM 의 80 번 포트로 온 요청을 컨테이너의 80 번 포트로 보냄 |
| 끝의 `nginx:alpine` | 실행할 이미지. `alpine` 은 크기가 작은 리눅스인 Alpine 으로 만든 이미지의 태그 |

## 03. 컨테이너 안 들여다보기

- [ ] 요청 기록과 웹 페이지 파일 보기. 로그에 방금 브라우저가 보낸 `GET /` 요청이 있습니다

  **VM**

  ```bash
  # 컨테이너 web 의 로그를 봅니다
  docker logs web
  # 실행 중인 컨테이너 web 안에서 ls 명령을 실행합니다. 이 폴더에 웹 페이지 파일이 있습니다
  docker exec web ls /usr/share/nginx/html
  ```

- [ ] 컨테이너 안의 웹 페이지를 바꾸고 브라우저를 새로고침하기

  **VM**

  ```bash
  # 컨테이너 web 안에서 따옴표 안의 명령을 실행해 index.html 의 내용을 바꿉니다
  docker exec web sh -c 'echo "<h1>hello docker</h1>" > /usr/share/nginx/html/index.html'
  ```

- [ ] 컨테이너를 지우고 같은 이미지로 다시 실행한 뒤 새로고침하기

  **VM**

  ```bash
  # 컨테이너 web 을 지웁니다. -f: 실행 중이어도 멈추고 지웁니다
  docker rm -f web
  # 같은 이미지로 컨테이너를 새로 만들어 실행합니다
  docker run -d --name web -p 80:80 nginx:alpine
  ```

처음 화면으로 돌아왔습니다. 컨테이너 안에서 바꾼 파일은 컨테이너를 지우면 함께 사라지고, 이미지는 바뀌지 않습니다. 남겨야 할 코드는 이미지에 담고, 남겨야 할 데이터는 4단계의 볼륨에 저장합니다.

## 04. 내 웹 페이지를 담은 이미지 만들기

**Dockerfile** 은 이미지를 만드는 순서를 적은 파일입니다. `docker build` 가 이 파일을 읽어 이미지를 만드는 것을 **빌드**라고 합니다.

- [ ] 실행 중인 컨테이너를 지우고, 새 폴더에 웹 페이지 파일 만들기. `홍길동` 은 내 이름으로 바꿉니다

  **VM**

  ```bash
  # 컨테이너 web 을 지웁니다
  docker rm -f web
  # 홈 폴더에 web 폴더를 만들고 그 폴더로 이동합니다
  mkdir ~/web
  cd ~/web
  # 따옴표 안의 글을 index.html 파일에 저장합니다
  echo '<meta charset="utf-8"><h1>홍길동의 웹 페이지</h1>' > index.html
  # 편집기 nano 로 Dockerfile 을 엽니다
  nano Dockerfile
  ```

- [ ] 편집기 nano 에 아래 두 줄을 적고, `Ctrl+O`, `Enter`, `Ctrl+X` 를 차례로 눌러 저장하고 나오기

  ```dockerfile
  FROM nginx:alpine
  COPY index.html /usr/share/nginx/html/
  ```

  | 명령 | 하는 일 |
  |---|---|
  | `FROM` | 시작할 이미지. nginx 가 들어 있는 이미지에 내 파일을 더함 |
  | `COPY` | 내 폴더의 파일을 이미지의 폴더로 복사 |

- [ ] 이미지를 빌드해 실행하고, 브라우저에서 내 웹 페이지 보기

  **VM**

  ```bash
  # Dockerfile 을 읽어 이미지를 만듭니다. -t my-web: 이미지의 이름   끝의 점(.): 빌드에 쓸 파일이 있는 지금 폴더
  docker build -t my-web .
  # 방금 만든 이미지로 컨테이너를 실행합니다
  docker run -d --name web -p 80:80 my-web
  ```

## 05. Compose 로 실행하기

`docker run` 은 실행할 때마다 옵션을 모두 입력해야 합니다. **Docker Compose** 는 이 옵션을 `compose.yaml` 에 적어 두고 명령 하나로 실행합니다.

- [ ] 실행 중인 컨테이너를 지우고 `compose.yaml` 만들기. 아래와 똑같이 단계마다 두 칸씩 들여 쓰고, 04절처럼 `Ctrl+O`, `Enter`, `Ctrl+X` 로 저장하고 나옵니다

  **VM**

  ```bash
  # 컨테이너 web 을 지웁니다
  docker rm -f web
  # 편집기 nano 로 compose.yaml 을 엽니다
  nano compose.yaml
  ```

  ```yaml
  services:
    web:
      build: .
      ports:
        - "80:80"
  ```

  | 설정 | 뜻 |
  |---|---|
  | `services` | 실행할 서비스의 목록. 서비스마다 컨테이너가 하나씩 실행됨 |
  | `web` | 서비스 이름. `docker compose` 명령에서 컨테이너를 가리킬 때 씀 |
  | `build: .` | 이 폴더의 `Dockerfile` 로 이미지를 빌드함 |
  | `ports` | `docker run` 의 `-p` 와 같음 |

- [ ] 실행하고 상태와 로그 보기. 브라우저에는 04절과 같은 페이지가 나옵니다

  **VM**

  ```bash
  # compose.yaml 에 적은 컨테이너를 만들어 뒤에서 실행합니다. 이미지가 없으면 먼저 빌드합니다
  docker compose up -d
  # compose.yaml 로 실행한 컨테이너의 상태를 봅니다
  docker compose ps
  # 컨테이너의 로그를 봅니다
  docker compose logs
  ```

- [ ] 웹 페이지의 글을 바꾸고 다시 빌드해 실행한 뒤 새로고침하기

  **VM**

  ```bash
  # index.html 의 내용을 새 글로 바꿉니다
  echo '<meta charset="utf-8"><h1>Compose 로 다시 실행했습니다</h1>' > index.html
  # --build: 이미지를 다시 빌드한 뒤 실행합니다. 적지 않으면 전에 만든 이미지를 그대로 씁니다
  docker compose up -d --build
  ```

- [ ] 컨테이너를 멈추고 지우기. 4단계에서 쇼핑몰이 80 번 포트를 쓰므로 꼭 지웁니다

  **VM**

  ```bash
  # compose.yaml 로 실행한 컨테이너를 멈추고 지웁니다
  docker compose down
  # 실행 중인 컨테이너가 없는지 봅니다
  docker ps
  ```

## 06. 명령 정리

| 하는 일 | `docker` | `docker compose` |
|---|---|---|
| 이미지 받기 | `docker pull 이미지` | `docker compose pull` |
| 이미지 빌드 | `docker build -t 이름 .` | `docker compose build` |
| 실행 | `docker run -d --name 이름 -p 80:80 이미지` | `docker compose up -d` |
| 실행 중인 컨테이너 보기 | `docker ps` | `docker compose ps` |
| 로그 보기 | `docker logs 이름` | `docker compose logs` |
| 컨테이너 안에서 명령 실행 | `docker exec 이름 명령` | `docker compose exec 서비스 명령` |
| 멈추고 지우기 | `docker rm -f 이름` | `docker compose down` |

## 07. 안 될 때

| 보이는 것 | 확인할 곳 |
|---|---|
| `The container name "/web" is already in use` | `docker rm -f web` 으로 전에 만든 컨테이너를 지우고 다시 실행 |
| `Bind for 0.0.0.0:80 failed: port is already allocated` | `docker ps` 로 80 번 포트를 쓰는 컨테이너를 찾아 지우기 |
| 브라우저가 한참 기다리다 실패함 | 방화벽 규칙의 포트와 대상 태그, VM 의 네트워크 태그, 주소가 `http` 인지 |
| 페이지를 바꿨는데 화면이 그대로임 | `Ctrl+Shift+R`(Mac 은 `Cmd+Shift+R`)로 새로고침 |
