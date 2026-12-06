# ADR-0006 Python 側の SIL Kit は ctypes で薄く包む

## 背景
SIL Kit には公式の Python バインディングが見つからなかった（調査時点）。Plant は Python で書く要件がある。

## 選択肢
- 公式 C API を ctypes で包む
- C++ バインディングを pybind11 で作る
- Plant を C/C++ にする（要件に反する）

## 決定
`plant/src/plant/silkit_capi.py` に、CAN に必要な関数だけの ctypes ラッパ（約 100 行）を置く。

## 理由
- 追加のビルドが不要で、配布物が増えない
- 公式の C API は ABI が安定しており、ctypes と相性が良い
- **このサンプルで唯一の「自作」部分**なので、1 ファイルに隔離した

## 差し替えるには
公式の Python バインディングが出たら、`CanNode` クラス（`on_frame`, `start`, `send`, `close`）を同じ形で作り直す。
