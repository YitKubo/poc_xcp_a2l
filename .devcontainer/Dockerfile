# SILS x XCP x A2L ハンズオン用の開発コンテナ。
# バージョンはすべて ARG で固定する（差し替え時はここだけ変える）。
FROM ubuntu:24.04

ARG SILKIT_VERSION=5.0.8
ARG A2LTOOL_VERSION=3.4.2
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
      build-essential cmake ninja-build git curl unzip ca-certificates \
      python3 python3-venv pkg-config \
      tcpdump iproute2 \
      plantuml graphviz fonts-noto-cjk \
    && rm -rf /var/lib/apt/lists/*

# uv (Python パッケージ管理)
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /usr/local/bin/

# Vector SIL Kit (公式リリースのビルド済みパッケージ)
RUN curl -fsSL -o /tmp/silkit.zip \
      https://github.com/vectorgrp/sil-kit/releases/download/v${SILKIT_VERSION}/SilKit-${SILKIT_VERSION}-ubuntu-24.04-x86_64-gcc.zip \
    && unzip -q /tmp/silkit.zip -d /opt && rm /tmp/silkit.zip \
    && ln -s /opt/SilKit-${SILKIT_VERSION}-ubuntu-24.04-x86_64-gcc /opt/silkit
ENV SILKIT_DIR=/opt/silkit
ENV PATH=/opt/silkit/SilKit/bin:$PATH

# a2ltool (ELF/DWARF から A2L を作る OSS)
RUN curl -fsSL -o /tmp/a2ltool.zip \
      https://github.com/DanielT/a2ltool/releases/download/v${A2LTOOL_VERSION}/a2ltool-linux-v${A2LTOOL_VERSION}.zip \
    && unzip -q /tmp/a2ltool.zip -d /usr/local/bin && chmod +x /usr/local/bin/a2ltool && rm /tmp/a2ltool.zip

ENV UV_LINK_MODE=copy UV_PROJECT_ENVIRONMENT=/opt/venv
ENV PATH=/opt/venv/bin:$PATH
WORKDIR /work
