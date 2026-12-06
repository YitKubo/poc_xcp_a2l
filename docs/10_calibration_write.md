# 10 RAM ライト（適合）

## この章で学ぶこと
- XCP で RAM を**書き換える**手順（`SET_MTA` + `DOWNLOAD`）
- MEASUREMENT と CHARACTERISTIC を、コードで区別して守る方法
- パラメータを変えると挙動が変わることを、テストで確かめる

計測（読む）の次の段階が**適合（キャリブレーション）**です。ECU を作り直さずに、動作中のパラメータを調整します。

## 実コード: `XcpClient.write()`
```python
def write(self, name, value):
    s = self.symbols[name]
    if s.kind != "CHARACTERISTIC":                         # ① 観測専用は拒否
        raise PermissionError(f"{name} は MEASUREMENT なので書き込めない（観測専用）")
    self.master.setMta(s.address, s.ext)                   # ② 書き込み先アドレスを設定 (SET_MTA)
    self.master.download(struct.pack(s.fmt, value))        # ③ バイト列を書く (DOWNLOAD)
```

| 手順 | XCP コマンド | 意味 |
|---|---|---|
| ② | `SET_MTA`（0xF6） | MTA（Memory Transfer Address）= 「次に読み書きする場所」を決める |
| ③ | `DOWNLOAD`（0xF0） | MTA の位置へデータを書く（MTA は書いた分だけ進む） |

読み出しの `SHORT_UPLOAD` は「アドレスを指定して一発」でしたが、書き込みは**場所を先に決めて、そこへ書く**2 段階です（`SHORT_DOWNLOAD` という 1 発のコマンドもあります）。

## なぜ MEASUREMENT を拒否するのか
A2L の分類は「人間の意図」の表明です。

- **MEASUREMENT** = 観測する値。`g_speed_meas` や `g_duty` は**制御が毎周期書き換える**ので、外から書いてもすぐ上書きされるか、制御を壊すだけです。
- **CHARACTERISTIC** = 調整してよいパラメータ。`g_kp`, `g_ki`

XCP のプロトコル自体は RAM の「どこでも」書けてしまいます。だから**ツール側（ここでは `write()`）で守る**のが実用上の安全策です。

## テスト（`tests/test_09_ram_write.py`）
| テスト | 確かめること |
|---|---|
| `test_write_and_read_back` | `g_kp` を 0.05 に書き、読み戻して一致する |
| `test_measurement_is_read_only` | `g_duty` への書き込みが `PermissionError` になる |
| `test_ki_zero_loses_disturbance_rejection` | `g_ki` を 0 にすると、外乱後に目標へ戻れない |

3 つ目が「適合の効果」です。06 章の `test_disturbance_rejection` では積分項のおかげで 1000rpm に戻りましたが、`g_ki = 0` にして同じ外乱を与えると、5% 以上低いまま戻りません。
**VECU を再ビルドせずに、制御の性格を変えた**ことになります。

```python
xcp.write("g_ki", 0.0)                 # 積分を止める（RAM を書き換える）
fresh_plant.set_load(300.0)            # 外乱
rows = xcp.poll(["g_speed_meas"], seconds=4.0, interval=0.010)
assert last < TARGET * 0.95            # 戻らない
```
`restore_params` fixture が、テスト後に必ず元の値へ戻します（他のテストに影響を残さないため）。

## 実行
```bash
pytest tests/test_09_ram_write.py
```

## 実機では気をつけること（一般論）
- **書き込みは危険**: 走行中の ECU のパラメータを不用意に変えると、安全に関わります。許可制（seed & key による保護）や書き込み禁止領域が普通は設定されます。
- **キャリブレーションページ**: 実機の ECU は、パラメータを FLASH（基準）と RAM（作業用）の 2 面で持ち、作業用の面を書き換えて試すことが多いです。このサンプルは**単純な RAM 変数を直接書いている**ので、ページ切替はありません。
- **整合性**: 複数のパラメータをまとめて変えたいとき、書き込みの途中を制御が読むと中途半端な値を使います。実機では専用の仕組みで 1 周期の境目に反映させます。ここでは 1 変数ずつの書き込みなので問題になりません。
- 書き込んだ値は**再起動で消えます**（RAM なので）。恒久化するにはソースの初期値を変えます。

## 確認クイズ
1. `g_kp` を 10 倍にして、ステップ応答のオーバーシュートがどう変わるか確かめてください。
2. `write("g_speed_meas", 0)` はなぜ `PermissionError` になりますか？ この制限は XCP の仕様ですか？
