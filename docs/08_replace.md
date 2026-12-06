# 07 差し替えガイド

部品ごとの「どこを変えるか」です。疎結合なので、ほとんどが 1 か所の変更で済みます。

| 変えたいもの | 変える場所 | 影響しないもの |
|---|---|---|
| XCP スレーブを別実装に | `vecu/src/xcp/xcp_if.c` と `cmake/FetchXCPlite.cmake` | 制御ロジック、A2L 生成、テスト |
| XCP マスタを別ツール（CANape 等）に | `tests/helpers/xcp_client.py`（`read()`、`poll()`、`measure()` の中身） | VECU、Plant |
| A2L 生成を別ツールに | `cmake/A2lGen.cmake` | VECU、テスト（A2L の形が同じなら） |
| トランスポートを UDP に | 実行時に `--xcp-transport udp`（既定は tcp） | 何も |
| 通信を CAN から Ethernet などに | `vecu/src/io/can_io.c` と `plant/.../participant.py`（SIL Kit は Ethernet も対応） | 制御ロジック、XCP |
| Plant のモデルを替える | `plant/src/plant/model.py`（`step(duty, dt)` を持つクラスなら何でも） | VECU、通信 |
| Plant を別言語・別ツールに | SIL Kit に参加すれば何でもよい（DBC に従うだけ） | VECU、テスト以外 |
| 制御ロジックを替える | `vecu/src/app/` | 通信、XCP |
| 計測する変数を増やす | `vecu/CMakeLists.txt` の名前リスト | それ以外 |
| SIL Kit / a2ltool の版を上げる | `.devcontainer/Dockerfile` の `ARG` | それ以外 |

## 実機に近づけるときの注意
- 実機の ECU は PIE ではなく**固定アドレス**であることが多く、その場合 A2L の番地は ELF の値そのまま（ベース 0）になります。XCPlite のベース設定が変わる点に注意。
- 実機では XCP スレーブが A2L を自分で持ち、GET_ID で上げることもあります（XCPlite は実行時 A2L 生成も可能）。
- このサンプルの A2L にはトランスポート情報（IF_DATA）が入っていません。pyXCP は接続先をコード側の設定で持つためです。CANape などに読ませるときは、IF_DATA を `template.a2l` に追記してください。
