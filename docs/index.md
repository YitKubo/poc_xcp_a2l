# SILS で XCP / A2L を手を動かして学ぶ

車載ソフト(ECU)の変数を「走らせたまま覗く」仕組み（XCP と A2L）を、**PC の中だけで**試せるサンプルです。
実機も専用ツールも要りません。

## 学ぶ順番

| 章 | 内容 | 動かすもの |
|---|---|---|
| [00 全体像](00_overview.md) | 何がどこで動くか | — |
| [00a 基礎知識](00a_basics.md) | XCP / A2L / TCP・UDP / CAN / SIL Kit を初めて知る人向け | — |
| [01 環境構築](01_setup.md) | コンテナを用意してビルドする | `docker compose` |
| [02 ビルドと A2L 生成](02_build_a2l.md) | A2L が自動で作られる様子を読む | `cmake`, `a2ltool` |
| [03 SIL Kit と CAN](03_silkit_can.md) | VECU と プラントをつなぐ | `sil-kit-registry`, `vecu`, `python -m plant` |
| [04 XCP で RAM を読む](04_xcp_ram_read.md) | 通信のバイト列まで追う | `pytest`, `tcpdump` |
| [05 ポーリング計測](05_polling.md) | SHORT_UPLOAD の繰り返しで連続計測。仕組みと限界 | `pytest` |
| [06 pytest で操作と判定](06_pytest.md) | 合否を自動で出す | `pytest` |
| [07 DAQ（応用）](07_daq.md) | ECU が送ってくる周期計測。ポーリングとの比較 | `pytest` |
| [08 差し替えガイド](08_replace.md) | 部品を入れ替える | — |

困ったら [用語集](glossary.md)。「なぜこの部品を選んだか」は [decisions/](decisions/) にあります。

## 各章の読み方

各章は「この章で学ぶこと → 実行するコマンド → 期待される出力 → 見るべき成果物 → なぜこうしているか → 確認クイズ」の順です。
コマンドはすべてリポジトリのルートで、`docker compose run --rm dev bash` で入ったコンテナの中で実行します。
