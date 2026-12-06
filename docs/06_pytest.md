# 06 pytest で操作と判定

## この章で学ぶこと
- Plant の操作と XCP の計測を、1 つのテストの中で組み合わせる
- fixture による起動・停止の自動化

## テストの一覧（学習順）

| ファイル | 確かめること |
|---|---|
| `test_01_a2l.py` | A2L の番地が ELF と一致 |
| `test_02_xcp_connect.py` | XCP につながる |
| `test_03_ram_read.py` | RAM が読める。タスクが 100Hz で動く |
| `test_04_poll_measure.py` | ポーリングで 10ms ごとに取れ、CSV が残る |
| `test_05_plant_control.py` | Plant の操作が CAN 越しに VECU の RAM に届く |
| `test_06_closed_loop.py` | ステップ応答と外乱抑制が基準を満たす（ポーリングで計測） |
| `test_07_daq_measure.py` | DAQ で 10ms ごとに取れ、CSV が残る（応用） |
| `test_08_poll_vs_daq.py` | ポーリングと DAQ を比較（重複・取りこぼし）（応用） |
| `test_09_ram_write.py` | RAM ライト。`g_ki` を 0 にすると外乱から戻らない（[10 章](10_calibration_write.md)） |

## 実行するコマンド
```bash
pytest                          # 全部（約 55 秒）
pytest --xcp-transport udp      # UDP で全部（既定は TCP）
pytest tests/test_06_closed_loop.py -k disturbance
```

## 仕組み（`tests/conftest.py`）
`session` スコープの fixture が、依存の順に起動します。

```
registry → vecu → plant(in-process) → xcp(接続)
```
テストの終了時に逆順で止まります。ログは `build/reports/vecu.log` に残ります。

## 判定の例（test_06）
```python
fresh_plant.set_target(1000.0)                       # Plant を操作
speeds, last_1s = _speeds(xcp.poll(["g_speed_meas"], 5.0, interval=0.01))  # XCP（ポーリング）で RAM を計測
assert speeds.max() < 1000 * 1.15                    # オーバーシュート < 15%
assert last_1s == approx(1000, rel=0.01)             # 最後の 1 秒の平均は ±1%
```
「操作」は Plant の Python API（SIL Kit 経由）、「観測」は XCP（RAM を直接）。
**VECU のコードを一切変えずに**中の変数で合否が出せるのが XCP 計測の価値です。

## 失敗したら
1. `build/reports/vecu.log` を見る
2. `python -m plant` で手動実行して挙動を見る（[03 章](03_silkit_can.md)）
3. `tcpdump` で XCP を見る（[04 章](04_xcp_ram_read.md)）

## 確認クイズ
1. 閾値（15% や ±1%）を変えるとどのテストが先に落ちますか？ 試してみましょう。
2. `g_ki` を 0 にしたら `test_disturbance_rejection` はどうなると思いますか？（`xcp.write("g_ki", 0.0)` で試せます。[10 章](10_calibration_write.md)）
