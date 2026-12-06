# 02 ビルドと A2L 生成

## この章で学ぶこと
- A2L が「ビルドの副産物」として自動で作られること
- A2L の中身の読み方、ELF との対応

## 流れ

![ビルドの流れ](diagrams/svg/02_build_flow.svg)

`cmake/A2lGen.cmake` が、VECU のリンク直後（POST_BUILD）に次を実行します。

```bash
a2ltool vecu/a2l/template.a2l --elffile build/vecu/vecu \
  --measurement g_speed_meas --measurement g_duty ... \
  --characteristic g_kp --characteristic g_ki \
  --check --output build/vecu.a2l
```

- `template.a2l` は「枠だけ」のファイル（プロジェクト名と型の並び方のルール）。
- 変数ごとの番地・型は ELF の DWARF から a2ltool が取ります。**番地は手で書きません。**
- 計測したい変数は `vecu/CMakeLists.txt` に**名前を並べるだけ**です。構造体メンバは `g_ctrl_state.integrator` のように書きます。

## 実行するコマンド

```bash
cat build/vecu.a2l | sed -n 14,50p            # A2L を読む
readelf -s build/vecu/vecu | grep -E ' g_(kp|speed_meas)$'   # ELF 側を見る
```

## 期待される出力（番地は環境で変わります）

A2L:
```
/begin CHARACTERISTIC g_kp "characteristic for g_kp"
  VALUE 0x22014 __FLOAT32_IEEE_Z 0 NO_COMPU_METHOD ...
/begin MEASUREMENT g_speed_meas ...
  FLOAT32_IEEE NO_COMPU_METHOD 0 0 ...
  ECU_ADDRESS 0x21060
```
ELF:
```
   434: 0000000000022014     4 OBJECT  GLOBAL DEFAULT   25 g_kp
```
**A2L の番地と ELF のシンボル値が一致**しています。これを自動で確かめるのが `tests/test_01_a2l.py` です。

## MEASUREMENT と CHARACTERISTIC の違い
| 種類 | 意味 | このサンプルの例 |
|---|---|---|
| MEASUREMENT | 実行中に**変わっていく値**（観測する） | `g_speed_meas`, `g_duty` |
| CHARACTERISTIC | **設定値（パラメータ）**（適合で調整する） | `g_kp`, `g_ki` |

どちらも RAM 上の変数なので、読み方（`SHORT_UPLOAD`）は同じです。

## 読み方のコツ
- 型は `FLOAT32_IEEE`（float）や `ULONG`（uint32）。読んだバイト列の解釈に使います。
- 番地が「ロード先からの距離」なので、**PIE でビルド**しています（`CMakeLists.txt` のコメント参照）。
- ビルドオプション `-g`（デバッグ情報）が無いと a2ltool は何も読めません。

## なぜこうしているか
→ [ADR-0002 a2ltool](decisions/0002-a2ltool.md)

## 確認クイズ
1. `g_kp` の型を `double` に変えて再ビルドすると、A2L のどこが変わりますか？
2. 新しい変数 `g_foo` を計測対象にするには、どのファイルのどこを変えますか？
