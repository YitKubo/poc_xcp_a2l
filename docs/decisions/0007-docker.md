# ADR-0007 実行環境を Docker コンテナにする

## 背景
gcc、cmake、SIL Kit、a2ltool、PlantUML など多くの道具を、版を揃えて使う必要がある。

## 選択肢
- Docker（Dev Container 対応）
- ホストに直接インストール

## 決定
`.devcontainer/Dockerfile` と `docker-compose.yml`。版は `ARG` で固定。

## 理由
- 誰の環境でも同じ版で再現できる
- ホストを汚さない
- VS Code の Dev Container でもそのまま開ける

## 差し替えるには
Dockerfile の `ARG` を変える。コンテナを使わない場合は、同じ道具を apt と uv で入れれば動く。
