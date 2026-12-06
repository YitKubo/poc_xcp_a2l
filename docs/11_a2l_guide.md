# 11 A2L 読解ガイド

実際に生成された `build/vecu.a2l`（抜粋）を、1 行ずつ読みます。番地は環境で変わります。

## 全体の構造
```
/begin PROJECT XCP_A2L_SILS ""          ← プロジェクト（外枠）
  /begin HEADER ... /end HEADER
  /begin MODULE vecu ""                 ← ECU 1 台分
    /begin MOD_COMMON ... /end          ← 共通の約束（バイト順など）
    /begin CHARACTERISTIC ...           ← パラメータ
    /begin MEASUREMENT ...              ← 観測値
    /begin RECORD_LAYOUT ...            ← 値のメモリ上の並び
  /end MODULE
/end PROJECT
```
`/begin X … /end X` が 1 つの定義です。**`template.a2l` が外枠と MOD_COMMON**、**a2ltool が中の変数と RECORD_LAYOUT** を作ります（`cmake/A2lGen.cmake`）。

## MOD_COMMON — 共通の約束（`vecu/a2l/template.a2l`）
```
/begin MOD_COMMON ""
  BYTE_ORDER MSB_LAST          ← 「MSB_LAST」= リトルエンディアン（下位バイトが先）
  ALIGNMENT_BYTE 1  ALIGNMENT_WORD 2  ALIGNMENT_LONG 4
  ALIGNMENT_FLOAT32_IEEE 4  ALIGNMENT_FLOAT64_IEEE 8  ALIGNMENT_INT64 8
/end MOD_COMMON
```
- `MSB_LAST` はリトルエンディアンの意味です（名前が直感と逆なので注意）。`tests/helpers/a2l.py` の `"<f"` の `<` に対応します。
- ALIGNMENT は、各型が何バイト境界に置かれるかです。

## MEASUREMENT — 観測する値
```
/begin MEASUREMENT g_speed_meas "measurement for symbol g_speed_meas"
  FLOAT32_IEEE NO_COMPU_METHOD 0 0 -3.4028234663852886e38 3.4028234663852886e38
  ECU_ADDRESS 0x21060
  SYMBOL_LINK "g_speed_meas" 0
/end MEASUREMENT
```
| 部分 | 意味 | コードでの使われ方 |
|---|---|---|
| `g_speed_meas` | 名前（テストが引く鍵） | `symbols["g_speed_meas"]` |
| `"measurement for …"` | 説明文 | — |
| `FLOAT32_IEEE` | **データ型**（4 バイトの float） | `Symbol.fmt = "<f"`, `size = 4` |
| `NO_COMPU_METHOD` | **換算式なし**（生の値 = 物理値） | 下の「換算式」参照 |
| `0 0` | 分解能・精度（未指定） | — |
| `-3.4e38 … 3.4e38` | 下限・上限 | — |
| `ECU_ADDRESS 0x21060` | **番地**（ロード先からの距離） | `Symbol.address` → `SHORT_UPLOAD` の番地 |
| `SYMBOL_LINK "g_speed_meas" 0` | ELF 上のシンボル名。**更新（`a2ltool --update`）に使われる** | — |

構造体メンバは名前が `g_ctrl_state.integrator` のようにドット付きになり、`ECU_ADDRESS` は構造体の先頭 + メンバのオフセットです（`test_01` で「構造体の範囲内か」を検査）。

## CHARACTERISTIC — 調整するパラメータ
```
/begin CHARACTERISTIC g_kp "characteristic for g_kp"
  VALUE 0x22014 __FLOAT32_IEEE_Z 0 NO_COMPU_METHOD -3.4028234663852886e38 3.4028234663852886e38
  SYMBOL_LINK "g_kp" 0
/end CHARACTERISTIC
```
| 部分 | 意味 |
|---|---|
| `VALUE` | **種類**。単一の値（他に `CURVE` `MAP` = テーブル、`ASCII` = 文字列など） |
| `0x22014` | 番地 |
| `__FLOAT32_IEEE_Z` | **RECORD_LAYOUT の名前**（型はここから引く） |
| `NO_COMPU_METHOD` / `0` / 上下限 | 換算式 / 最大差 / 範囲 |

`A2lSymbols` は `CHARACTERISTIC` の型を、この `RECORD_LAYOUT` から引いています（`{rl.name: rl.fnc_values.datatype}`）。MEASUREMENT は型を直接持つので引かなくて済む、という違いがあります。

## RECORD_LAYOUT — 値の並び
```
/begin RECORD_LAYOUT __FLOAT32_IEEE_Z
  FNC_VALUES 1 FLOAT32_IEEE ROW_DIR DIRECT
/end RECORD_LAYOUT
```
`FNC_VALUES` = 実際の値の置き方。位置 1 に `FLOAT32_IEEE`、並びは行方向、値そのもの（`DIRECT`）という意味です。単一の `VALUE` ではこれだけですが、テーブル（`MAP`）では軸の情報も並びます。

## このサンプルにない要素（実機の A2L ではよく出る）
### 換算式（COMPU_METHOD）— 生の値を物理値へ
このサンプルは float で持つので生の値がそのまま物理値ですが、整数で持つ ECU も多いです。たとえば速度を 0.1rpm 単位の `uint16` で持つなら:
```
/begin COMPU_METHOD CM_rpm_0_1 "0.1 rpm/bit" LINEAR "%6.1" "rpm"
  COEFFS_LINEAR 0.1 0                  ← 物理値 = 0.1 × 生値 + 0
/end COMPU_METHOD
```
`MEASUREMENT` の `NO_COMPU_METHOD` の位置に `CM_rpm_0_1` を書きます。**DBC の `(0.1,0)` とほぼ同じ考え方**です（`SpeedMeas` の係数）。
`tests/helpers/` にはまだこの変換の実装がありません。必要なら `Symbol` に係数を持たせ、`read()` で掛けます。

### その他
| 要素 | 内容 |
|---|---|
| `ECU_ADDRESS_EXTENSION` | アドレス拡張。このサンプルは 0 なので書かれていない |
| `MATRIX_DIM` | 配列（`g_buf[8]` など） |
| `IF_DATA XCP …` | トランスポート（IP・ポート）、DAQ の能力、イベント一覧。**このサンプルは入れていない**（[08 章](08_replace.md)） |
| `GROUP` / `FUNCTION` | 変数のグループ分け |

## 自分で確かめる
```bash
grep -c "begin MEASUREMENT" build/vecu.a2l                   # 計測の数
a2ltool build/vecu.a2l --check                                # A2L の整合性
a2ltool build/vecu.a2l --elffile build/vecu/vecu --update ADDRESSES --output /tmp/u.a2l   # ELF の番地で更新（出力の書式が変わるので diff は出る）
```
