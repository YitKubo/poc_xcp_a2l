# ADR-0005 信号の定義を DBC にし、仮想 CAN で送る

## 背景
VECU と Plant で信号（duty、速度、目標）を受け渡す。定義が 2 言語で食い違うと不具合になる。

## 選択肢
- 仮想 CAN + DBC
- SIL Kit の Data Pub/Sub に構造体のバイト列を載せる
- 独自の JSON

## 決定
SIL Kit の CAN コントローラ + DBC。C は `cantools generate_c_source`、Python は cantools で encode/decode。

## 理由
- DBC は車載の標準で、ツールも豊富
- 定義が 1 ファイルなので C と Python が食い違わない
- ビットのシフトやスケールを手書きしない

## 差し替えるには
`interfaces/vecu_plant.dbc` を編集。ビルドで C が再生成される。
