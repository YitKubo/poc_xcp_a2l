# 03 SIL Kit と CAN

## この章で学ぶこと
- VECU と Plant が SIL Kit の仮想 CAN でつながる様子
- DBC がインタフェースの唯一の正であること

## 流れ

![閉ループ](diagrams/svg/07_can_loop_seq.svg)

| フレーム | ID | 向き | 信号 |
|---|---|---|---|
| `VecuCmd` | 0x100 | VECU → Plant | `Duty` [%] |
| `PlantStatus` | 0x200 | Plant → VECU | `SpeedMeas` [rpm] |
| `TargetCmd` | 0x300 | Plant → VECU | `TargetSpeed` [rpm]（試験側が与える目標） |

定義は `interfaces/vecu_plant.dbc` だけです。

## 実行するコマンド
受付(registry) → VECU → Plant の順に起動するスクリプトを用意しています（Ctrl-C で全部止まります）。

```bash
scripts/run_sim.sh 1000        # 目標速度 1000 rpm
```

中身は次の 3 行です。1 つずつ手で実行して、何が起きるか見てみましょう。

```bash
sil-kit-registry --listen-uri silkit://127.0.0.1:8501 &     # 受付
./build/vecu/vecu --silkit-config config/silkit.yaml &       # VECU
PYTHONPATH=plant/src python -u -m plant --target 1000        # Plant（目標 1000 rpm）
```

## 期待される出力
```
speed=  651.5 rpm  duty= 40.2 %  steps=50
speed= 1014.1 rpm  duty= 39.7 %  steps=100
speed= 1076.0 rpm  duty= 35.4 %  steps=150     <- 少しオーバーシュート
...
speed= 1000.0 rpm  duty= 33.3 %  steps=750     <- 目標に整定
```
`steps` は 0.5 秒で約 50 増えます（= 10ms 周期）。

## 見るべきところ
- `vecu/src/io/can_io.c`: SIL Kit の C API で参加者・CAN コントローラを作り、受信コールバックと送信を行う。
- `plant/src/plant/silkit_capi.py`: 同じ C API を Python の ctypes で包んだ薄いラッパ（SIL Kit に公式の Python 版が無いため）。
- 信号の変換（`×0.01` など）は **cantools が DBC から作ったコード**に任せ、手で書いていません。

## 補足: 時刻同期について
SIL Kit には「仮想時間を全員で揃えて進める」機能（time synchronization）もありますが、このサンプルでは**使っていません**。
VECU が実時間の 10ms でペースを作り、Plant はそれに従って 1 ステップ進めます。XCP の DAQ を人間の時間で観察しやすくするためです。

## なぜこうしているか
→ [ADR-0004 SIL Kit](decisions/0004-silkit.md)、[ADR-0005 CAN+DBC](decisions/0005-can-dbc.md)、[ADR-0006 ctypes ラッパ](decisions/0006-ctypes-wrapper.md)

## 確認クイズ
1. 目標速度は誰が VECU に伝えていますか？
2. `Duty` の生値が 3340 のとき、物理値はいくつですか？（→ DBC の係数を見る）
