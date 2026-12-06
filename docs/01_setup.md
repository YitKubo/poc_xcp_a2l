# 01 環境構築

## この章で学ぶこと
- 必要なツールが全部コンテナに入っていること
- ビルドと依存パッケージの入れ方

## 前提
Docker と Docker Compose が使えること（Windows は WSL2 上で可）。

## 実行するコマンド

```bash
# 1. コンテナ（gcc, cmake, SIL Kit, a2ltool, uv, PlantUML 入り）を作る。初回は数分
docker compose build

# 2. コンテナに入る（以降はすべてこの中で実行）
docker compose run --rm dev bash

# 3. Python の依存を入れる（pyxcp, pya2ldb, cantools, pytest ...）
uv sync

# 4. ビルド（XCPlite は初回に自動で取得される）
cmake --preset default
cmake --build --preset default
```

## 期待される出力
最後に次の行が出ます。

```
Consistency check complete. No problems found.   <- a2ltool が A2L を検査した
```

## 見るべき成果物
| ファイル | 中身 |
|---|---|
| `build/vecu/vecu` | VECU の実行ファイル |
| `build/vecu.a2l` | 自動生成された A2L |
| `build/generated/vecu_plant.c/.h` | DBC から生成された C コード |

## 道具とバージョン
すべて `.devcontainer/Dockerfile` の `ARG` に集約しています（SIL Kit 5.0.8 / a2ltool 3.4.2）。XCPlite は `cmake/FetchXCPlite.cmake` のタグ（v2.0.1）です。

## なぜこうしているか
コンテナにすると、誰の PC でも同じ版で再現でき、部品の差し替えも Dockerfile の 1 行で済みます。→ [ADR-0007](decisions/0007-docker.md)

## 確認クイズ
1. `vecu.a2l` は誰が作りましたか？
2. SIL Kit の版を上げるにはどこを変えますか？
