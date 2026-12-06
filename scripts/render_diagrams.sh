#!/usr/bin/env bash
# docs/diagrams/*.puml -> docs/diagrams/svg/*.svg （PlantUML。コンテナ内で実行する）
set -euo pipefail
cd "$(dirname "$0")/../docs/diagrams"
mkdir -p svg
plantuml -tsvg -charset UTF-8 -o svg ./*.puml
echo "generated: $(ls svg | wc -l) svg files"
