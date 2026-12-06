# ADR-0003 XCP マスタに pyXCP と pya2l を使う

## 背景
pytest から XCP で RAM を読み、DAQ で計測したい。

## 選択肢
- pyXCP + pya2ldb（OSS）
- 自作の XCP クライアント
- 商用ツールの API（CANape など）

## 決定
pyXCP を XCP マスタ、pya2ldb（import 名 `pya2l`）を A2L の読み取りに使い、薄いヘルパ `tests/helpers/` に包む。

## 理由
- Python から使え、pytest との相性が良い
- TCP/UDP の切り替えは設定の `protocol` だけ
- ヘルパ（`read`, `measure`）に包んだので、ツールを替えてもテストは変わらない
- 注意: pyXCP の DAQ ポリシーは Master 生成時に渡す設計なので、`XcpClient` は 1 つのポリシーを使い回している

## 差し替えるには
`tests/helpers/xcp_client.py` を書き換える。`read(name)`、`poll(names, seconds)`、`measure(names, seconds)` の形を保てばテストは無修正。
