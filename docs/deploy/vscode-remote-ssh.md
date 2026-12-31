# VS Code Remote - SSH로 VM에 접속하기

VS Code의 **Remote - SSH** 확장으로 `shop-vm`에 접속하면 VM에 있는 파일을 탐색기에서 열고, 같은 창의 터미널에서 Docker를 실행할 수 있습니다. VM과 키는 [VM 준비](https://sookmyung-sesac-ai-classroom.vercel.app/docs/guide-vm-setup) 01~04절에서 만든 것을 씁니다.

## 01. 내 컴퓨터에서 확장 설치하기

① GCP의 **VM 인스턴스** 목록에서 `shop-vm`이 실행 중인지 확인하고, `shop-ip`의 고정 외부 IP를 적어 둡니다. 접속할 사용자는 `student`, 내 컴퓨터에 저장한 개인키는 `~/.ssh/shop-vm`입니다.

② 내 컴퓨터의 VS Code에서 왼쪽 **확장(Extensions)** 아이콘을 누릅니다. `Remote - SSH`를 검색하고 게시자가 **Microsoft**인 항목을 설치합니다. [Remote - SSH 설치 페이지](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-ssh)

③ 내 컴퓨터의 터미널에서 `ssh -V`로 OpenSSH가 있는지 확인합니다. Windows에서 `ssh`를 찾을 수 없으면 **선택적 기능**(Optional Features)에서 **OpenSSH 클라이언트**를 설치하고 VS Code를 다시 엽니다. [Windows OpenSSH 설치 안내](https://learn.microsoft.com/en-us/windows-server/administration/openssh/openssh_install_firstuse#install-openssh-server--client)

## 02. SSH 설정 파일에 VM 등록하기

① 명령 팔레트를 엽니다. Mac은 `Cmd+Shift+P`, Windows는 `Ctrl+Shift+P`입니다.

② `Remote-SSH: Open SSH Configuration File...`을 선택합니다. Mac에서는 내 홈 폴더의 `~/.ssh/config`, Windows에서는 내 사용자 폴더의 `.ssh\config`를 고릅니다.

③ 아래 항목에서 `고정외부IP`를 01절에서 확인한 주소로 바꿉니다. 이미 `Host shop-vm` 항목이 있으면 그 항목을 고칩니다. 처음 등록한다면 파일에 아래 항목을 추가하고 저장합니다.

```ssh-config
Host shop-vm
    HostName 고정외부IP
    User student
    IdentityFile ~/.ssh/shop-vm
    IdentitiesOnly yes
```

`Host`는 VS Code에서 고를 접속 이름입니다. `HostName`에는 VM의 IP 주소만 적습니다. `IdentityFile`은 Mac과 Windows에서 같은 표기로 쓰며, `.pub`가 붙지 않은 개인키 파일을 가리킵니다. `IdentitiesOnly yes`는 이 설정에 지정한 키로 인증하도록 합니다.

## 03. VM에 접속해 폴더와 터미널 열기

① 명령 팔레트에서 `Remote-SSH: Connect to Host...`를 고른 뒤 `shop-vm`을 선택합니다. VM 운영체제를 묻는 경우 **Linux**를 선택합니다. 처음 접속할 때는 서버의 호스트 키를 확인하는 창이 나올 수 있습니다. 접속 주소와 지문을 확인하고 **Continue**를 누릅니다. 지문을 확인하는 방법은 아래 05절에 있습니다. 첫 연결에서는 VS Code가 VM에 필요한 구성 요소를 설치합니다. [VS Code의 원격 호스트 접속 안내](https://code.visualstudio.com/docs/remote/ssh-tutorial)

② 새 창 왼쪽 아래에 **SSH: shop-vm**이 보이면 연결된 상태입니다. **File > Open Folder...** 또는 탐색기의 **Open Folder**에서 `/home/student`를 엽니다. 실습 중 `shop-backend`를 VM에 받은 뒤에는 `/home/student/shop-backend`를 엽니다.

③ 원격 창에서 **Terminal > New Terminal**을 누르고 아래를 실행합니다. `whoami`는 `student`, `hostname`은 `shop-vm`을 출력합니다. `docker ps`가 제목 줄만 출력하면 접속은 성공했고 실행 중인 컨테이너는 0개입니다.

```bash
whoami
hostname
docker ps
```

처음 접속해 Docker 소켓 권한 오류가 나오면, 원격 터미널에서 [VM 준비](https://sookmyung-sesac-ai-classroom.vercel.app/docs/guide-vm-setup) 05절의 Docker 그룹 추가 명령을 실행합니다. **File > Close Remote Connection**을 누르고 `shop-vm`에 다시 접속한 뒤 새 터미널에서 `docker ps`를 확인합니다.

## 04. 실습 중 두 창 사용하기

| 창 | 하는 일 |
|---|---|
| 내 컴퓨터에서 `shop-backend`를 연 VS Code 창 | 코드 수정, commit, push, `.env`를 VM으로 보내는 `scp` |
| 왼쪽 아래에 **SSH: shop-vm**이 보이는 VS Code 창 | VM의 파일 확인, VM에서 `git pull`, `docker`와 `docker compose` 실행 |

원격 창에서 열어 보는 프로젝트는 VM에 있는 사본입니다. 실습 4단계의 `.env` 복사는 내 컴퓨터의 VS Code 창에서 실행합니다. 원격 작업이 끝나면 **File > Close Remote Connection**으로 연결을 닫습니다. [VS Code의 원격 연결 안내](https://raw.githubusercontent.com/microsoft/vscode-docs/main/docs/remote/ssh.md)

## 05. 접속이 실패했을 때

<details>
<summary>오류에 따라 확인하기</summary>

| 보이는 것 | 확인할 것 |
|---|---|
| `Permission denied (publickey)` | `User student`와 `IdentityFile ~/.ssh/shop-vm`을 확인합니다. VM에는 `shop-vm.pub`의 공개키가 등록되어 있어야 합니다. |
| `Connection timed out` | VM이 실행 중인지, `HostName`에 고정 외부 IP를 넣었는지, 지금 네트워크에서 VM의 SSH 포트(TCP 22)에 연결할 수 있는지 확인합니다. |
| 호스트 키가 바뀌었다는 경고 | 해당 IP의 VM을 다시 만들었는지 확인하고, 새 VM의 지문과 접속 창의 지문을 대조합니다. |
| `permission denied while trying to connect to the Docker daemon socket` | Docker 그룹에 추가한 뒤에도 계속 나오면, 같은 VM에 연결된 VS Code 창을 모두 닫고 `Remote-SSH: Kill VS Code Server on Host...`에서 `shop-vm`을 고른 뒤 다시 접속합니다. |

호스트 키 지문은 VM 인스턴스 목록의 **SSH** 버튼으로 브라우저 터미널을 열고 아래 명령으로 확인할 수 있습니다. 접속 창에 표시된 키 유형과 같은 줄의 `SHA256:` 값을 비교합니다.

```bash
for key in /etc/ssh/ssh_host_*_key.pub; do ssh-keygen -lf "$key"; done
```

원인을 찾기 어려우면 명령 팔레트에서 **Remote-SSH: Show Log**를 열고 실패한 줄을 확인합니다.

</details>

## 06. 체크리스트

> **핵심 정리**
>
> - [ ] 내 컴퓨터의 SSH 설정에 `shop-vm`을 등록했습니다.
> - [ ] 새 VS Code 창의 왼쪽 아래에 **SSH: shop-vm**이 표시됩니다.
> - [ ] 원격 터미널에서 `student`로 접속한 것을 확인하고 `docker ps`를 실행했습니다.
> - [ ] 실습에서 내 컴퓨터의 터미널과 VM의 터미널을 구분할 수 있습니다.
