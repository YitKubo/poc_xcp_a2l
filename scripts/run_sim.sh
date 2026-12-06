#!/usr/bin/env bash
# 手動で SILS を動かす（registry -> VECU -> Plant）。Ctrl-C で全部止まる。コンテナ内で実行する。
set -euo pipefail
cd "$(dirname "$0")/.."
TARGET="${1:-1000}"
trap 'kill $(jobs -p) 2>/dev/null || true' EXIT
sil-kit-registry --listen-uri silkit://127.0.0.1:8501 >/dev/null 2>&1 &
sleep 1
./build/vecu/vecu --silkit-config config/silkit.yaml "${@:2}" &
sleep 1
PYTHONPATH=plant/src python -u -m plant --target "$TARGET"
