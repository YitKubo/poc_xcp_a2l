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

## リファレンスと応用

| 章 | 内容 |
|---|---|
| [09 APIリファレンス](09_api_reference.md) | **自分たちが書いた関数・クラス**の一覧。ソースコードの読み順つき |
| [10 RAM ライト（適合）](10_calibration_write.md) | `write()` と、パラメータを変えると挙動が変わるテスト |
| [11 A2L 読解ガイド](11_a2l_guide.md) | 実際の A2L を 1 行ずつ読む。換算式など実機の A2L との差 |
| [12 トラブルシューティング](12_troubleshooting.md) | 症状 → 原因 → 対処 |
| [13 演習と解答集](13_exercises.md) | 手を動かす演習と、全クイズの解答 |
| [14 XCP プロトコル早見表](14_xcp_cheatsheet.md) | コマンド・エラーコード・パケット構造 |
| [15 実機・自分のプロジェクトへ](15_porting.md) | 持ち込みの手順と注意点 |
| [16 XCP のしくみ](16_xcp_mechanics.md) | 要求のしくみ、複数 ECU・複数マスタ、RAM 特化の理由、TCP と UDP |

困ったら [用語集](glossary.md)。「なぜこの部品を選んだか」は [decisions/](decisions/) にあります。

## 各章の読み方

各章は「この章で学ぶこと → 実行するコマンド → 期待される出力 → 見るべき成果物 → なぜこうしているか → 確認クイズ」の順です。
コマンドはすべてリポジトリのルートで、`docker compose run --rm dev bash` で入ったコンテナの中で実行します。
