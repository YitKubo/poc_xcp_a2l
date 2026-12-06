# ADR-0004 VECU と Plant の接続に SIL Kit を使う

## 背景
VECU と Plant を別プロセスでつなぎ、実機の CAN に近い形で通信させたい。

## 選択肢
- SIL Kit（Vector 社の OSS、MIT）
- 自作のソケット通信
- FMI/FMU 連携

## 決定
SIL Kit の registry と participant を使う。時刻同期は使わず、VECU が実時間 10ms でペースを作る。

## 理由
- 要件（SIL Kit 使用）
- CAN / Ethernet / LIN など複数の通信を同じ枠組みで扱える
- 時刻同期を使わない理由: DAQ を実時間で観察しやすく、構成も単純にしたかったため。使いたければ lifecycle と time sync を足せる

## 差し替えるには
`vecu/src/io/can_io.c` と `plant/src/plant/participant.py` が SIL Kit に触る唯一の場所。
