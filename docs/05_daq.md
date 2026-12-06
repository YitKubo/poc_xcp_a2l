# 05 DAQ（周期計測）

## この章で学ぶこと
- 「1 回読む」と「連続で受け取る」の違い
- イベント（10ms タスク）と DAQ の関係

## 流れ

![DAQ](diagrams/svg/05_daq_seq.svg)

`SHORT_UPLOAD` は毎回「読んで」と頼みます。**DAQ** は最初に「この変数を、このイベントのたびに送って」と設定すると、
VECU が **自分のタイミングで**送り続けます。

- **イベント**: VECU の中の「サンプリングする瞬間」。このサンプルでは `xcp_if_event_10ms()` が 10ms 周期タスクの末尾で `XcpEvent()` を呼びます（`vecu/src/xcp/xcp_if.c`）。
- 同じイベントで取った変数は**同じ瞬間の値**になります（読むたびに時刻がずれる `SHORT_UPLOAD` との違い）。

## 実行するコマンド

```bash
pytest tests/test_04_daq_measure.py
cat build/reports/daq_04.csv | head
```

## 期待される出力
```
timestamp,g_speed_meas,g_duty
0,19.2000007...,11.5777988...
12841178,25.7000007...,11.9220991...
```
1 秒で約 100 行（10ms 周期）。`tests/test_04_daq_measure.py` が 80〜120 行であることを判定します。

## 見るべきところ
- `tests/helpers/xcp_client.py` の `measure()`: pyXCP の `DaqList`（変数の並びとイベント番号）を作り、ポリシー（受信コールバック）でサンプルをためる。
- タイムスタンプは ECU 側の時計です。取りこぼしの判断にはサンプル数や CTR を使います。

## なぜこうしているか
→ [ADR-0003 pyXCP](decisions/0003-pyxcp.md)

## 確認クイズ
1. イベントを「10ms」から「100ms」に変えると、1 秒のサンプル数はどうなりますか？
2. 速度と duty を別々の `SHORT_UPLOAD` で読むと、なぜ「同じ瞬間」にならないのですか？
