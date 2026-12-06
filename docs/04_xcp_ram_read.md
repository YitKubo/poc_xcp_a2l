# 04 XCP で RAM を読む

## この章で学ぶこと
- A2L の名前から番地を引き、XCP で VECU の RAM を 1 回読む手順
- 実際に流れるバイト列を自分の目で読む
- UDP と TCP の違いを確かめる

## 実行するコマンド

```bash
# テストを 1 つ走らせる（受付・VECU・Plant は pytest が自動で起動・停止する）
pytest tests/test_02_xcp_connect.py tests/test_03_ram_read.py

# TCP でも同じテストが通ることを確認
pytest tests/test_02_xcp_connect.py tests/test_03_ram_read.py --xcp-transport tcp
```

## 何が起きているか

![RAM リードの流れ](diagrams/svg/04_xcp_read_seq.svg)

`tests/helpers/xcp_client.py` の `read("g_kp")` は次の 3 歩です。

1. A2L から `g_kp` を引く → 番地 `0x22014`、型 `FLOAT32_IEEE`（4 バイト）
2. `SHORT_UPLOAD`（4 バイト, 番地 0x22014）を送る
3. 返ってきた 4 バイトを float として解釈する → `0.02`

## 通信を覗く（tcpdump）
別のターミナルで（または VECU を起動してから）取得します。

```bash
tcpdump -i lo -n -xx udp port 5555
```

私の環境で取れた実際のやりとりです（UDP ペイロードのみ。番地は環境で変わります）。

| 向き | バイト列 | 読み方 |
|---|---|---|
| → | `02 00 00 00` `ff 00` | XCP ヘッダ(LEN=2, CTR=0) + **CONNECT**(FF), モード 0 |
| ← | `08 00 00 00` `ff 05 80 f8 00 02 01 01` | 肯定応答(FF)。`f8`=MAX_CTO 248、`0200`=MAX_DTO 512 |
| → | `08 00 01 00` `f4 04 00 00` `14 20 02 00` | **SHORT_UPLOAD**(F4)、4 バイト、アドレス拡張 0、**番地 0x00022014**（リトルエンディアン） |
| ← | `05 00 01 00` `ff` `0a d7 a3 3c` | 肯定応答 + データ 4 バイト = `0x3ca3d70a` = **0.02f** |
| → | `01 00 02 00` `fe` | **DISCONNECT**(FE) |

見るポイント:
- 先頭 4 バイトは **XCP on Ethernet のヘッダ**（LEN: 2 バイト、CTR: 2 バイト）。要求と応答で CTR が揃います。
- `14 20 02 00` が **A2L に書かれた番地**そのものです（`0x22014`）。「A2L の番地が通信に載る」ことが見えます。
- 応答の `ff` が肯定、エラーなら `fe` が返ります。

## UDP と TCP の違いを確かめる
XCP の中身は同じで、**LEN と CTR を含む上のバイト列は変わりません**。違いは運び方だけです。

| 観点 | UDP（既定） | TCP |
|---|---|---|
| 接続 | 手続き不要 | 最初に接続を張る |
| 欠落 | 起こりうる。CTR の飛びで気づく | 再送されるので起きない |
| 順序 | 入れ替わりうる | 保証される |
| 遅延 | 小さく安定 | 再送時に揺れる |
| 向く用途 | 高頻度の DAQ | 確実に届けたい設定・書き込み |

```bash
tcpdump -i lo -n udp port 5555     # --xcp-transport udp のとき
tcpdump -i lo -n tcp port 5555     # --xcp-transport tcp のとき（SYN/ACK が見える）
```

## なぜ XCP は CAN を通らないのか
計測は大量のデータを流すため、CAN（最大 8 バイト、低速）では足りません。
また、制御用の通信と計測用の通信を分けると、計測が制御に影響しません。

## なぜこうしているか
→ [ADR-0001 XCPlite](decisions/0001-xcplite.md)、[ADR-0003 pyXCP](decisions/0003-pyxcp.md)、[ADR-0008 UDP 既定](decisions/0008-udp-default.md)

## 確認クイズ
1. SHORT_UPLOAD の要求の中で、A2L から来た情報はどの部分ですか？
2. 同じ変数を 1000 回読むのと DAQ で受け取るのとで、通信量はどう変わりますか？（→ 次の章）
3. CTR が 5 の次に 7 が来たら、何が起きたと考えられますか？
