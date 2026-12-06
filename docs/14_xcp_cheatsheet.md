# 14 XCP プロトコル早見表

XCPlite のヘッダ（`xcp.h`）で確認した値です。通信の読み方は [04 章](04_xcp_ram_read.md) を参照。

## パケット（XCP on Ethernet）
```
[ LEN (2B) ][ CTR (2B) ][ XCP パケット (LEN バイト) ]       ← すべてリトルエンディアン
   ヘッダ(4B)             要求: コマンド(CMD) + 引数        応答: 0xFF(肯定) + データ / 0xFE(エラー) + エラーコード
```
TCP も UDP も同じです。違いは運び方だけ（TCP は byte のストリームなので、`LEN` で区切りを読む）。

## このサンプルで使うコマンド
| コード | 名前 | 使う場所 | 要求の形 → 応答 |
|---|---|---|---|
| `FF` | CONNECT | `connect()` | `FF 00` → `FF` + リソース, 通信モード, MAX_CTO, MAX_DTO, バージョン |
| `FE` | DISCONNECT | `close()` | `FE` → `FF` |
| `FD` | GET_STATUS | `test_02` | セッションの状態 |
| `F4` | **SHORT_UPLOAD** | `read()` / `poll()` | `F4 [size] 00 [ext] [addr 4B]` → `FF` + データ |
| `F6` | **SET_MTA** | `write()` | 次に読み書きする場所を設定 |
| `F0` | **DOWNLOAD** | `write()` | `F0 [size] [データ…]`（MTA へ書く） |
| `D5` `D4` `D3` | ALLOC_DAQ / ODT / ODT_ENTRY | `measure()` | DAQ のメモリ割り当て |
| `E2` `E1` | SET_DAQ_PTR / WRITE_DAQ | `measure()` | 「どの変数を、どの番地から何バイト」 |
| `E0` | SET_DAQ_LIST_MODE | `measure()` | DAQ リストとイベントの対応づけ |
| `DD` | **START_STOP_SYNCH** | `measure()` | 全 DAQ の開始 / 停止 |
| `D6` | FREE_DAQ | `measure()` 後 | DAQ 設定の解放 |

実際に取ったバイト列の読み方は [04 章](04_xcp_ram_read.md)。

## 他に知っておくと便利なコマンド
| コード | 名前 | 内容 |
|---|---|---|
| `FA` | GET_ID | ID（A2L のファイル名など）を取得 |
| `F5` | UPLOAD | MTA から連続して読む（大きなデータ） |
| `ED` | SHORT_DOWNLOAD | アドレス指定で 1 発書き込み |
| `F8` `F7` | GET_SEED / UNLOCK | 保護の解除（seed & key） |
| `EB` | SET_CAL_PAGE | キャリブレーションページの切替 |
| `DC` | GET_DAQ_CLOCK | ECU の時計を取得 |
| `DA` `D9` `D7` | GET_DAQ_PROCESSOR_INFO / RESOLUTION_INFO / EVENT_INFO | DAQ の能力・イベント一覧 |

## エラー応答
応答が `FE [エラーコード]` のとき。

| コード | 名前 | 意味・このサンプルでの原因 |
|---|---|---|
| `10` | CMD_BUSY | 処理中 |
| `11` | DAQ_ACTIVE | DAQ 動作中は実行できない |
| `20` | CMD_UNKNOWN | 未対応のコマンド |
| `21` | CMD_SYNTAX | 引数の誤り |
| `22` | OUT_OF_RANGE | 範囲外（SHORT_UPLOAD のサイズ超過など） |
| `23` | WRITE_PROTECTED | 書き込み禁止 |
| `24` | ACCESS_DENIED | アクセス不可。**アドレス拡張のずれ**でも出る（[12 章](12_troubleshooting.md)） |
| `25` | ACCESS_LOCKED | 保護中（seed & key が必要） |
| `29` | SEQUENCE | 手順の誤り（DAQ の設定順など） |
| `2A` | DAQ_CONFIG | DAQ の設定が不正 |
| `30` | MEMORY_OVERFLOW | メモリ不足 |
| `31` | GENERIC | その他 |

## 用語
| 用語 | 意味 |
|---|---|
| MTA | Memory Transfer Address。`UPLOAD`/`DOWNLOAD` の対象位置。`SHORT_*` は MTA を指定込みで使う |
| MAX_CTO | コマンド（CTO）の最大長。このサンプルは 248。`SHORT_UPLOAD` は最大 247 バイト |
| MAX_DTO | DAQ データ（DTO）の最大長。このサンプルは 512 |
| ODT | DAQ リストの中の「1 パケット分」の単位 |
| PID | DAQ パケットの先頭バイト。どの ODT かを表す（0xFC 以上はコマンド応答・イベント用） |
| CTR | Ethernet ヘッダの連番。UDP の欠落検出に使う（TCP では OS が欠落を防ぐ） |
