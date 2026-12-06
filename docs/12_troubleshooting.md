# 12 トラブルシューティング

「症状 → 原因 → 対処」の表です。多くは、このサンプルを作る途中で**実際に出会ったもの**です。

## まず見る場所
1. `build/reports/vecu.log` — VECU の標準出力（XCP の起動ログ、エラー）
2. `pytest -x -v` — 最初の失敗で止めて詳しく見る
3. 手動実行して切り分ける — `scripts/run_sim.sh`（[03 章](03_silkit_can.md)）

## ビルド・環境
| 症状 | 原因 | 対処 |
|---|---|---|
| `Could not find CANTOOLS` | Python の仮想環境が無い、またはログインシェル（`bash -l`）で PATH が初期化された | `uv sync` を実行。コンテナでは `bash -lc` ではなく `bash -c` を使う |
| `ModuleNotFoundError: pya2ldb` | パッケージ名と import 名が違う | `pip` 名は `pya2ldb`、**import は `pya2l`** |
| `No module named plant.__main__`（手動実行） | `plant/src` が Python のパスに無い | `PYTHONPATH=plant/src python -u -m plant …`（pytest は `pyproject.toml` で設定済み） |
| 手動実行して何も表示されない | 出力がバッファされたまま、`timeout` で止められた | `python -u`（バッファなし） |
| ビルドしたのに結果が古い | 古い `vecu.a2l` と新しい ELF の不一致 | `cmake --build --preset default` を必ず通す。迷ったら `rm -rf build` から |
| `build/` が消せない（ホストで） | コンテナが root で作ったファイル | `docker compose run --rm dev rm -rf build` |
| SVG の日本語が欠ける・はみ出す | コンテナに日本語フォントが無い | Dockerfile の `fonts-noto-cjk`（入れ済み。イメージを再ビルド） |
| PATH 変更が反映されない | Dockerfile を変えたのに**イメージを再ビルドしていない** | `docker compose build` |

## VECU・XCP
| 症状 | 原因 | 対処 |
|---|---|---|
| 起動直後に `Assertion xcp_get_base_addr() != NULL` | `-no-pie` でビルドした（ロード先が 0 になる） | PIE のままにする（`CMakeLists.txt` のコメント参照） |
| `ACCESS_DENIED`（XCP のエラー 0x24）で読めない | アドレス拡張がずれている。XCPlite が `CASDD`（絶対 = 拡張 1）で、A2L は拡張 0 | `FetchXCPlite.cmake` の `OPTION_CAL_SEGMENTS_ABS`。起動ログの `Addressing scheme=XCPLITE__ACSDD` を確認 |
| `XCPonEth - epoll backend is not connected` | pyXCP の `Master` を作っただけで、トランスポートを開いていない | `master.__enter__()`（`with` と同じ）を呼ぶ。`XcpClient.connect()` がやっている |
| pyXCP のタイムアウト | VECU が動いていない、ポートが違う、トランスポートが VECU とテストで一致していない | `vecu.log` の `XCP on TCP/UDP` を確認。`ss -ltn \| grep 5555`（TCP）/ `ss -lun`（UDP） |
| `Address already in use`（5555 / 8501） | 前回の `vecu` や registry が残っている | `pkill vecu; pkill sil-kit-registry` |
| `[error] Connection to SIL Kit Registry was lost` | registry を先に止めた | 終了時なら**正常**。実行中に出るなら registry を先に起動する |
| 起動ログ `XCP Master closed TCP connection!` | TCP で、テスト終了時に切断した | 正常 |

## SIL Kit・Plant
| 症状 | 原因 | 対処 |
|---|---|---|
| Plant の `steps` が増えない | VECU がまだ接続していない、CAN の名前（`CAN1`）が違う | VECU → Plant の順に起動。両方のネットワーク名を確認 |
| 速度が 0 のまま | 目標が 0 のまま。`TargetCmd` は Plant 側が送る | `set_target()` / `--target` を指定 |
| 起動直後にフレームが失われる | 相手のコントローラが見つかる前に送った | 数周期で解消（VECU が毎周期送り続けるため）。テストは起動後 1〜2 秒待つ |
| 起動時に落ちる（Python） | コールバックオブジェクトが GC された | `CanNode._handler` に保持している（[09 章](09_api_reference.md)） |

## pytest
| 症状 | 原因 | 対処 |
|---|---|---|
| `test_01` が落ちる | A2L と ELF の食い違い | 再ビルド。`readelf -s build/vecu/vecu` と `build/vecu.a2l` を見比べる |
| `test_03` の `task_counter` が 80〜120 に収まらない | 負荷の高い環境で 10ms が崩れた | 他の重い処理を止めて再実行。許容幅を広げるなら `test_03` の閾値 |
| `test_06` / `test_09` が時々落ちる | 判定の閾値に対し、環境の揺れが大きい | `pytest -k closed_loop` で再実行して頻度を確認。閾値と待ち時間を見直す |
| `test_08` の `delta0` 判定が落ちる | PC が遅く、全力ポーリングが速くなかった | 判定は「全力ポーリングの半分以上が重複」。極端に遅い環境では緩める |
| DAQ のタイムスタンプに同じ値が並ぶ | ECU 側のタイムスタンプ解像度が粗い | サンプル数で判定する（このサンプルの方針） |
| TCP で全部通るのに `--xcp-transport udp` が不安定 | パケット欠落（実機・WSL のネットワーク経由で起きやすい） | `tcpdump` で CTR の飛びを確認（[04 章](04_xcp_ram_read.md)） |

## 切り分けの手順（迷ったら）
```
① pytest tests/test_01_a2l.py          … A2L と ELF は合っている？         → 合っていない: 再ビルド
② scripts/run_sim.sh                   … VECU と Plant はつながっている？  → steps が増えない: SIL Kit
③ pytest tests/test_02_xcp_connect.py  … XCP につながる？                  → 失敗: ポート・トランスポート
④ pytest tests/test_03_ram_read.py     … RAM が読める？                    → ACCESS_DENIED: アドレス拡張
⑤ 上位のテスト（04〜09）                 … 計測・制御の判定
```
下の層から順に確かめると、原因の層が分かります。
