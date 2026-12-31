# 1단계 VM 준비

파일: `vm-startup.sh`

이 단계를 마치면 VS Code 의 터미널에서 VM 에 접속해 `docker` 명령을 쓸 수 있고, 인터넷에서 접속할 수 있게 VM 의 80번 포트가 열려 있습니다.

## 01. VM

내 컴퓨터에서 실행한 서비스는 컴퓨터를 끄면 멈추고, 다른 사람이 인터넷으로 접속하기도 어렵습니다. 그래서 계속 켜 둘 수 있는 VM 에 배포합니다.

| 용어 | 뜻 |
|---|---|
| VM(가상 머신) | 클라우드에서 빌려 쓰는 컴퓨터. 오늘은 구글 클라우드의 VM 한 대를 만듦 |
| 고정 외부 IP | 인터넷에서 VM 에 접속하는 주소. 따로 고정하지 않으면 VM 을 껐다 켤 때 바뀔 수 있음 |
| 포트 | 한 컴퓨터에서 요청을 어느 프로그램에 전달할지 구분하는 번호. 웹 서버는 보통 80 번을 씀 |
| 방화벽 규칙 | VM 의 몇 번 포트로 들어오는 요청을 받을지 정하는 설정 |
| SSH | 다른 컴퓨터에 안전하게 접속해 명령을 실행하는 방법 |
| SSH 키 | 비밀번호 대신 쓰는 파일 한 쌍. **공개키**는 접속할 VM 에 등록하고, **개인키**는 접속하는 쪽에만 둠 |

내 컴퓨터에는 Docker 를 설치하지 않습니다. 오늘 `docker` 명령은 모두 VM 에서 실행합니다.

## 02. SSH 키, VM, 방화벽 규칙 만들기

- [ ] 강의 사이트의 [VM 준비](https://sookmyung-sesac-ai-classroom.vercel.app/docs/guide-vm-setup) 문서를 따라 SSH 키 `shop-vm`, VM `shop-vm`, 고정 외부 IP `shop-ip`, 방화벽 규칙 `allow-shop-80` 만들기. 값은 아래 표와 같게 합니다

| 항목 | 값 | 이 값을 고른 이유 |
|---|---|---|
| 리전 | `asia-northeast3`(서울) | 가까운 곳에 있어 응답이 빠름 |
| 머신 유형 | `e2-small` | 이미지를 빌드하고 컨테이너 두세 개를 실행할 수 있는 메모리 2GB |
| 운영체제와 디스크 | Debian 12, 20GB | 이미지를 여러 개 저장할 수 있음 |
| 네트워크 태그 | `shop` | 방화벽 규칙을 적용할 VM 을 고르는 이름 |
| SSH 키 | 공개키 `shop-vm.pub` 의 내용 | 내 컴퓨터의 터미널에서 접속할 수 있음 |
| 시작 스크립트 | `vm-startup.sh` 의 내용 | VM 이 켜질 때 Docker 를 설치함 |
| 방화벽 규칙 | 대상 태그 `shop`, TCP `80` | 브라우저에서 접속할 포트만 엶 |

## 03. 접속해서 확인하기

- [ ] VS Code 에서 터미널을 하나 더 열고(터미널 창 오른쪽 위의 `+`) VM 에 접속하기. `고정외부IP` 자리에 `shop-ip` 의 주소를 넣습니다. `-i` 뒤에는 개인키 파일을 적습니다

  **내 컴퓨터**

  ```bash
  ssh -i $HOME/.ssh/shop-vm student@고정외부IP
  ```

- [ ] 처음 접속할 때 나오는 질문에 `yes` 를 입력하기. 줄 앞이 `student@shop-vm:~$` 로 바뀌면, 이 터미널에 입력하는 명령은 VM 에서 실행됩니다
- [ ] 내 사용자를 `docker` 그룹에 넣기. Docker 는 관리자 `root` 와 `docker` 그룹 사용자의 명령만 받습니다. 그룹에 넣으면 `sudo` 없이 `docker` 명령을 쓸 수 있습니다

  **VM**

  ```bash
  # 내 사용자($USER)를 docker 그룹에 더합니다. sudo: 관리자 권한으로 실행
  sudo usermod -aG docker $USER
  ```

- [ ] 오류가 없으면 `exit` 로 접속을 끊고, 같은 `ssh` 명령으로 다시 접속해 확인하기. 바뀐 그룹은 다시 접속해야 적용됩니다

  **VM**

  ```bash
  # Docker Compose 의 버전을 봅니다
  docker compose version
  # 시험용 이미지 hello-world 를 받아 실행합니다. --rm: 끝나면 컨테이너를 지웁니다
  docker run --rm hello-world
  ```

- [ ] `Hello from Docker!` 가 나오는지 보기

| 보이는 것 | 할 일 |
|---|---|
| `Permission denied (publickey)` | 사용자 이름이 `student` 인지, VM 에 등록한 것이 공개키 `shop-vm.pub` 의 내용인지 보기 |
| `REMOTE HOST IDENTIFICATION HAS CHANGED` | VM 을 지우고 다시 만들었을 때 나옴. `ssh-keygen -R 고정외부IP` 를 실행하고 다시 접속 |
| `docker: command not found`, `group 'docker' does not exist` | 시작 스크립트가 아직 Docker 를 설치하는 중일 수 있음. 1~2분 뒤 `docker` 그룹에 넣는 명령부터 다시 실행 |
| 몇 분이 지나도 `docker: command not found` | VM 을 만들 때 시작 스크립트를 넣었는지 보기. `sudo journalctl -u google-startup-scripts.service` 로 설치 기록을 볼 수 있음 |
| `permission denied while trying to connect to the Docker daemon socket` | `exit` 로 접속을 끊고 다시 접속 |
