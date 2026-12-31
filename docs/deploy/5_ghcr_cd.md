# 5단계 GHCR 와 자동 배포

파일: `.github/workflows/ci.yml`

이 단계를 마치면 PR 을 main 에 병합할 때마다 GitHub Actions 가 이미지를 만들어 GHCR 에 올리고, VM 이 그 이미지를 받아 실행합니다.

## 01. 이미지를 레지스트리로 배포하기

지금까지는 VM 에서 코드를 받아 이미지를 빌드했습니다. 이제 빌드는 GitHub Actions 의 러너가 하고, VM 은 완성된 이미지를 받아 실행만 합니다.

| | 4단계까지 | 5단계 |
|---|---|---|
| 이미지를 빌드하는 곳 | VM | GitHub Actions 의 러너 |
| 이미지를 두는 곳 | VM 안 | GHCR |
| VM 이 하는 일 | 코드 받기, 빌드, 실행 | 이미지 받기, 실행 |

**GHCR**(GitHub Container Registry)는 GitHub 의 이미지 레지스트리입니다. Docker Hub 에서 nginx 이미지를 받았듯이, GHCR 에 올린 쇼핑몰 이미지를 받습니다. 빌드는 메모리와 CPU 를 많이 쓰므로, VM 밖에서 빌드하면 실행 중인 서비스와 자원을 나눠 쓰지 않아도 됩니다. 검사를 통과한 코드로 만든 이미지가 그대로 배포되고, commit 번호를 붙인 이미지가 GHCR 에 남습니다.

## 02. 세 job

**CD**(Continuous Deployment, 지속적 배포)는 검사를 통과한 코드를 자동으로 배포하는 방법입니다.

<img src="images/cd_flow.webp" width="720" alt="PR 에서는 check 만 실행하고, main 에 병합하면 check, image, deploy 가 차례로 실행됨. image 는 이미지를 빌드해 GHCR 에 올리고, deploy 는 VM 이 GHCR 에서 이미지를 받아 실행하게 함">

| job | 하는 일 | PR 을 열 때 | main 에 병합할 때 |
|---|---|---|---|
| `check` | 린트, 타입 검사, 테스트 | 실행 | 실행 |
| `image` | 이미지를 빌드해 GHCR 에 올림 | 건너뜀 | `check` 가 통과하면 실행 |
| `deploy` | VM 이 이미지를 받아 실행하게 함 | 건너뜀 | `image` 가 성공하면 실행 |

`ci.yml` 에서는 아래 설정으로 job 의 순서와 조건을 정합니다.

| 설정 | 뜻 |
|---|---|
| `needs` | 먼저 성공해야 하는 job. 그 job 이 실패하거나 건너뛰면 실행하지 않음 |
| `if` | 실행하는 조건 |
| `permissions: packages: write` | GHCR 에 이미지를 올리는 권한 |
| `secrets.GITHUB_TOKEN` | GitHub 가 실행할 때마다 자동으로 만드는 토큰. 직접 등록하지 않음 |
| `secrets.VM_HOST` 등 | GitHub 에 직접 등록한 비밀 값. 로그에는 `***` 로 가려짐 |

이미지에는 commit 번호를 태그로 붙입니다. `deploy` 는 환경 변수 `IMAGE_TAG` 로 이번 commit 의 태그를 정하고, VM 은 그 이미지만 받습니다. `latest` 와 달리 태그만 보고 어느 코드로 만든 이미지인지 알 수 있고, 이전 이미지도 GHCR 에 남습니다.

### 배포에 실패하면

`deploy` 는 새 컨테이너를 실행한 뒤 `/health` 가 응답하는지, `/version` 의 commit 이 이번 commit 인지 확인합니다.

| 결과 | `deploy` 가 하는 일 |
|---|---|
| 성공 | VM 에서 이번 이미지에 `latest` 태그를 붙이고, VM 에 있던 이전 이미지를 지움 |
| 실패 | 새 앱의 로그를 VM 의 `~/deploy-failed.log` 에 저장하고, 이전 설정과 `latest` 이미지로 다시 실행한 뒤 실패로 끝냄 |

VM 의 `latest` 는 마지막으로 배포에 성공한 이미지입니다. 이렇게 이전 버전으로 되돌리는 일을 **롤백**이라고 합니다. 새 컨테이너를 켜고 확인하는 동안에는 서비스가 응답하지 않을 수 있습니다. VM 의 앱 이미지와 `compose.yaml`, `nginx.conf` 가 되돌아갑니다. main 의 코드와 DB 는 그대로이므로, 문제를 고친 새 PR 이나 Revert PR 을 이어서 병합합니다.

## 03. 배포용 SSH 키와 Secrets

1단계에서 만든 키는 내 컴퓨터가 VM 에 접속할 때 씁니다. 러너가 VM 에 접속할 때는 배포에만 쓰는 키를 따로 만듭니다. 공개키는 VM 에, 개인키는 접속하는 쪽인 GitHub 의 Secrets 에 둡니다.

- [ ] 배포에만 쓸 키를 만들고, VM 이 접속을 허락하는 공개키 목록 `authorized_keys` 에 공개키를 더하기

  **VM**

  ```bash
  # SSH 키 한 쌍을 만듭니다. -f: 저장할 파일   -N "": 암호 없음   -C: 키에 붙이는 이름
  ssh-keygen -t ed25519 -f ~/.ssh/shop_deploy_key -N "" -C github-actions-shop
  # 공개키를 authorized_keys 파일의 끝에 더합니다
  cat ~/.ssh/shop_deploy_key.pub >> ~/.ssh/authorized_keys
  ```

- [ ] 개인키 출력하기

  **VM**

  ```bash
  # 개인키의 내용을 출력합니다
  cat ~/.ssh/shop_deploy_key
  ```

- [ ] GitHub 의 `shop-backend` 저장소에서 **Settings > Secrets and variables > Actions** 를 열고, **New repository secret** 으로 아래 세 개를 등록하기

  | Name | Secret |
  |---|---|
  | `VM_HOST` | 고정 외부 IP. `http://` 는 넣지 않음 |
  | `VM_USER` | `student` |
  | `VM_SSH_KEY` | 개인키 전체. `-----BEGIN` 줄부터 `-----END` 줄까지 |

## 04. 직접 하기

- [ ] main 의 최신 코드에서 새 브랜치 만들기

  **내 컴퓨터**

  ```bash
  git switch main
  git pull
  git switch -c deploy-job
  ```

- [ ] TODO 3-1, 3-2: `image` job 에 먼저 성공해야 하는 job 과 실행하는 조건 적기
- [ ] TODO 3-3: 이미지를 빌드하고 GHCR 에 올리는 명령 적기
- [ ] TODO 3-4: `deploy` job 의 `script` 에 새 이미지를 받아 실행하는 명령 적기. 들여쓰기를 위의 `cd ~/shop-backend` 와 맞춥니다
- [ ] 브랜치를 GitHub 에 올리고 PR 만들기

  **내 컴퓨터**

  ```bash
  git add .
  git commit -m "이미지와 배포 job 작성"
  git push -u origin deploy-job
  ```

- [ ] PR 화면에서 `check` 는 통과하고 `image` 와 `deploy` 는 `Skipped` 인지 보기

## 05. 첫 자동 배포

- [ ] PR 을 병합하고, **Actions** 탭에서 방금 병합한 commit 의 실행 열기. `check`, `image`, `deploy` 가 차례로 실행됩니다
- [ ] 저장소 첫 화면 오른쪽의 **Packages** 에 `shop-backend` 가 생겼는지 보고, 눌러서 태그 보기
- [ ] `deploy` 의 로그 끝에 `배포 성공` 이 있는지 보기
- [ ] 배포에 성공했으면 VM 에서 개인키를 지우고 화면도 지우기

  **VM**

  ```bash
  # 개인키 파일을 지웁니다
  rm ~/.ssh/shop_deploy_key
  # 터미널 화면을 비웁니다
  clear
  ```

- [ ] `requests.http` 의 **배포 버전** 요청을 보내, `git_sha` 의 앞 일곱 글자가 GitHub 저장소 첫 화면에 보이는 마지막 commit 번호와 같은지 보기
- [ ] 고객 로그인 요청을 다시 보낸 뒤 **내 주문** 요청을 보내, 4단계에서 한 주문이 남아 있는지 보기

이제 VM 에서 `docker compose up -d --build` 를 실행하지 않습니다. 코드는 PR 로만 배포합니다.

배포가 실패하면 원인에 따라 다시 배포합니다.

- Secrets 를 고쳤으면 실패한 실행의 화면에서 **Re-run jobs > Re-run failed jobs** 를 누릅니다
- 파일을 고칠 때는 최신 main 에서 새 브랜치를 만들어 PR 로 병합합니다

| 보이는 것 | 확인할 곳 |
|---|---|
| `image` 의 로그에 `denied` | `image` job 의 `packages: write` |
| main 에서도 `image` 가 `Skipped` | TODO 3-2 의 조건 |
| `missing server host` | Secrets 의 이름 `VM_HOST` |
| `ssh: unable to authenticate` | `VM_USER`, `VM_SSH_KEY` 의 값, VM 의 `~/.ssh/authorized_keys`. 개인키를 이미 지웠으면 03절의 키 만들기부터 다시 하고 Secrets 의 `VM_SSH_KEY` 도 바꾸기 |
| `dial tcp ...: i/o timeout` | VM 이 켜져 있는지, `VM_HOST` 의 값 |
| `deploy` 의 로그에 `manifest unknown` 또는 `denied` | `compose.yaml` 의 이미지 이름이 **Packages** 에 보이는 이름과 같은지 |
| `실행 중인 코드가 이번에 배포한 commit 이 아닙니다` | TODO 3-4 의 명령 두 개, TODO 3-3 의 `--build-arg` |
| `/health 가 2분 안에 응답하지 않았습니다` | 새 앱이 응답하지 않아 이전 버전으로 되돌림. VM 에서 `tail -50 ~/deploy-failed.log` 로 새 앱의 로그 보기 |
| PR 에 `check` 가 나오지 않고 Actions 에 `workflow file issue` | `ci.yml` 의 들여쓰기 |

다음은 배포한 백엔드에 Next.js 화면을 연결하는 6단계입니다. 실습 저장소의 `day19_Docker_CD/day19_02_shop_front/README.md` 를 엽니다.

## 06. 응용(선택): 고친 코드를 배포하고 되돌리기

- [ ] 새 브랜치에서 `app/main.py` 의 `title="온라인 쇼핑몰"` 을 원하는 가게 이름으로 바꾸기

  **내 컴퓨터**

  ```bash
  git switch main
  git pull
  git switch -c shop-title
  ```

- [ ] commit 하고 push 한 뒤 PR 을 열어 병합하기. 배포가 끝나면 `http://고정외부IP/docs` 의 제목이 바뀝니다

  **내 컴퓨터**

  ```bash
  git commit -am "가게 이름 바꾸기"
  git push -u origin shop-title
  ```

  `git commit -am` 은 전에 commit 한 파일의 바뀐 내용을 담아 한 번에 기록합니다. 새로 만든 파일은 담지 않습니다.

- [ ] 병합한 PR 의 화면에서 **Revert** 를 누르고 **Create pull request** 로 되돌리는 PR 을 만들어 병합하기. 배포가 끝나면 가게 이름이 원래대로 돌아옵니다

배포한 코드에 문제가 있으면 이렇게 되돌립니다. main 의 기록을 지우지 않고, 변경을 되돌리는 commit 을 새로 더하는 방법입니다. 되돌린 코드도 같은 검사를 거쳐 배포됩니다.
