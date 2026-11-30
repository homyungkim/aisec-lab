# AISec Lab 실습 이미지
# 같은 이미지를 두 가지로 쓴다.
#   1) Windows: `docker export`로 rootfs tar를 뽑아 `wsl --import aisec-lab`(설치 프로그램이 한다)
#   2) macOS·Linux: docker run -it --rm -v ~/AISecLab:/home/student/aisec-lab ghcr.io/homyungkim/aisec-lab:2027.1
#
# 빌드: tools/build-rootfs.sh (프록시 CA가 필요한 빌드 환경이면 PROXY_CA_FILE을 준다. 이미지에는 남지 않는다.)
# 기준: 2026-11-30 리눅스 Python 3.11에서 실행형 Week 7개가 교수자용 expected와 같음을 확인했다.

ARG BASE=python:3.11-slim-trixie
FROM ${BASE}

ARG LAB_RELEASE=2027.1
ARG TORCH_VERSION=2.15.0
# Ollama: CPU용 실행 파일과 CPU 백엔드만 넣는다(GPU 라이브러리 제외). 모델은 넣지 않는다.
ARG OLLAMA_VERSION=latest
ARG INCLUDE_OLLAMA=1

ENV DEBIAN_FRONTEND=noninteractive \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    VIRTUAL_ENV=/opt/aisec/venv \
    PATH=/opt/aisec/venv/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
    MPLBACKEND=Agg \
    LANG=ko_KR.UTF-8

COPY build-env.sh /tmp/build-env.sh
COPY requirements.lock /tmp/requirements.lock
RUN --mount=type=secret,id=proxyca,required=false \
    sh /tmp/build-env.sh setup \
 && apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates curl sudo less nano zip unzip zstd procps locales tzdata bash-completion \
 && sed -i 's/^# *ko_KR.UTF-8/ko_KR.UTF-8/; s/^# *en_US.UTF-8/en_US.UTF-8/' /etc/locale.gen && locale-gen \
 && ln -sf /usr/share/zoneinfo/Asia/Seoul /etc/localtime && echo Asia/Seoul > /etc/timezone \
 && python3 -m venv /opt/aisec/venv \
 && /opt/aisec/venv/bin/pip install --upgrade pip \
 && /opt/aisec/venv/bin/pip install --index-url https://download.pytorch.org/whl/cpu "torch==${TORCH_VERSION}" \
 && /opt/aisec/venv/bin/pip install -r /tmp/requirements.lock \
 && /opt/aisec/venv/bin/pip check \
 && find /opt/aisec/venv -name '__pycache__' -prune -exec rm -rf {} + \
 && find /opt/aisec/venv -path '*/tests/*' -name '*.py' -delete \
 && if [ "$INCLUDE_OLLAMA" = 1 ]; then \
      base="https://github.com/ollama/ollama/releases"; \
      [ "$OLLAMA_VERSION" = latest ] && url="$base/latest/download" || url="$base/download/v${OLLAMA_VERSION}"; \
      mkdir -p /opt/ollama && cd /tmp \
      && { curl -fsSLo ollama.tar.zst "$url/ollama-linux-amd64.tar.zst" && tar --zstd -xf ollama.tar.zst -C /opt/ollama \
           || { curl -fsSLo ollama.tgz "$url/ollama-linux-amd64.tgz" && tar -xzf ollama.tgz -C /opt/ollama; }; } \
      && find /opt/ollama/lib/ollama -mindepth 1 -maxdepth 1 -type d -exec rm -rf {} + \
      && ln -sf /opt/ollama/bin/ollama /usr/local/bin/ollama \
      && rm -f /tmp/ollama.*; \
    fi \
 && useradd -m -u 1000 -s /bin/bash student \
 && echo 'student ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/student && chmod 0440 /etc/sudoers.d/student \
 && apt-get clean && rm -rf /var/lib/apt/lists/* /tmp/requirements.lock \
 && sh /tmp/build-env.sh cleanup && rm -f /tmp/build-env.sh

COPY wsl.conf /etc/wsl.conf
COPY motd.txt /etc/motd
COPY aisec/aisec /usr/local/bin/aisec
COPY aisec/selftest.py /opt/aisec/selftest.py
COPY aisec/entrypoint.sh /opt/aisec/entrypoint.sh
COPY lab/ /opt/aisec/lab/
RUN chmod 0755 /usr/local/bin/aisec /opt/aisec/entrypoint.sh \
 && echo "${LAB_RELEASE}" > /opt/aisec/RELEASE \
 && printf 'export PATH=/opt/aisec/venv/bin:$PATH\nexport MPLBACKEND=Agg\n' > /etc/profile.d/aisec.sh \
 && { echo 'export PATH=/opt/aisec/venv/bin:$PATH MPLBACKEND=Agg LANG=ko_KR.UTF-8'; \
      echo '[ -f /etc/motd ] && [ -z "$AISEC_QUIET" ] && cat /etc/motd'; \
      echo 'cd ~/aisec-lab 2>/dev/null || true'; \
      echo 'source <(aisec completion 2>/dev/null) 2>/dev/null || true'; } >> /home/student/.bashrc \
 && chown -R student:student /home/student

USER student
WORKDIR /home/student
ENTRYPOINT ["/opt/aisec/entrypoint.sh"]
CMD ["bash", "-l"]
