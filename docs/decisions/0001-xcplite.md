# ADR-0001 XCP スレーブに XCPlite を使う

## 背景
VECU から変数を XCP で見せたい。XCP の実装を自分で書くのは大変で、仕様の読み違いも起きやすい。

## 選択肢
- XCPlite（Vector 社の OSS、MIT）
- 自作
- 商用スタック（MICROSAR XCP など）

## 決定
XCPlite v2.0.1 を CMake の FetchContent でタグ固定して取り込む。

## 理由
- ASAM XCP の実装で、Linux 上で XCP on Ethernet（TCP/UDP）と DAQ が動く
- 独自設計を避けるという要件に合う
- A2L を実行時に作る機能もあるが、**ビルド時生成（a2ltool）の流れを学ぶため**このサンプルでは使わない
- アドレス拡張の割り当ては `OPTION_CAL_SEGMENTS_ABS` で「絶対アドレス=0」にそろえた（a2ltool の既定に合わせるため）

## 差し替えるには
`vecu/src/xcp/xcp_if.c` の 3 関数（init / event / shutdown）を別実装に置き換える。制御ロジックは XCP を知らないので影響しない。
