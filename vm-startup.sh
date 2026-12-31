#!/bin/bash
# GCE VM 시작 스크립트입니다. VM 을 만들 때 "고급 > 자동화 > 시작 스크립트" 칸에 이 파일 내용을 그대로 붙여 넣습니다.
# Debian 12, 13 이나 Ubuntu 22.04, 24.04 VM 에 Docker 공식 저장소로 Docker 와 Compose 플러그인, git 을 설치합니다.
# 시작 스크립트는 VM 이 켜질 때마다 root 로 실행되므로 이미 설치돼 있으면 설치는 건너뜁니다.
# 실행 기록 보기(VM 에서): sudo journalctl -u google-startup-scripts.service

set -euo pipefail  # 한 줄이라도 실패하면 멈춥니다

# 스왑: 메모리가 모자랄 때 디스크의 일부를 메모리처럼 쓰는 공간입니다. 2GB 를 만들고, VM 을 다시 켜도 쓰게 등록합니다
if [ ! -f /swapfile ]; then
  fallocate -l 2G /swapfile
  chmod 600 /swapfile
  mkswap /swapfile
  swapon /swapfile
  echo '/swapfile none swap sw 0 0' >> /etc/fstab
fi

if ! command -v docker >/dev/null 2>&1; then
  export DEBIAN_FRONTEND=noninteractive  # 설치 중에 묻는 화면을 띄우지 않습니다

  . /etc/os-release  # 운영체제 이름(ID: debian 또는 ubuntu)과 버전 이름(VERSION_CODENAME)을 읽습니다

  # Docker 공식 저장소의 서명 키를 받습니다
  apt-get update
  apt-get install -y -o DPkg::Lock::Timeout=300 ca-certificates curl git  # 다른 설치가 끝날 때까지 5분까지 기다립니다
  install -m 0755 -d /etc/apt/keyrings
  curl -fsSL "https://download.docker.com/linux/${ID}/gpg" -o /etc/apt/keyrings/docker.asc
  chmod a+r /etc/apt/keyrings/docker.asc

  # Docker 공식 저장소를 apt 목록에 더합니다(Docker 문서의 Install using the apt repository)
  cat > /etc/apt/sources.list.d/docker.sources <<EOF
Types: deb
URIs: https://download.docker.com/linux/${ID}
Suites: ${UBUNTU_CODENAME:-$VERSION_CODENAME}
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
EOF

  # Docker 엔진과 Compose 플러그인을 설치합니다. 설치가 끝나면 Docker 가 켜지고 VM 이 다시 켜질 때도 자동으로 켜집니다
  apt-get update
  apt-get install -y -o DPkg::Lock::Timeout=300 docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
fi

# /home 아래 사용자(SSH 로 접속한 적이 있는 사용자)를 docker 그룹에 넣어 sudo 없이 docker 를 쓰게 합니다
# 처음 SSH 로 접속한 사용자는 아직 목록에 없으므로 sudo usermod -aG docker $USER 를 한 번 실행하고 다시 접속합니다
for home in /home/*; do
  user=$(basename "$home")
  if id "$user" >/dev/null 2>&1; then
    usermod -aG docker "$user"
  fi
done

docker --version
docker compose version
