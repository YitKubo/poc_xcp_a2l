# 09 APIリファレンス（ソースコードツアー）

このサンプルで**自分たちが書いた関数・クラス**の一覧です。「どのファイルの、どの関数が、誰から呼ばれて、何をするか」を引けます。
読む順番のおすすめ: ① `vecu/src/main.c` → ② `ctrl.c` → ③ `can_io.c` → ④ `plant/` → ⑤ `tests/helpers/` → ⑥ `tests/conftest.py`

```
vecu/src/                      plant/src/plant/            tests/
 ├ main.c        周期ループ      ├ model.py    モータ         ├ conftest.py   起動と後始末
 ├ app/ctrl.*    制御(PI)        ├ participant.py 操作API      ├ helpers/a2l.py        A2L 名前引き
 ├ io/can_io.*   SIL Kit CAN     ├ silkit_capi.py C API 包み   ├ helpers/xcp_client.py XCP 操作
 └ xcp/xcp_if.*  XCPlite         └ __main__.py   手動実行      └ test_01〜09
```

---

## 1. VECU（C）

### `main.c` — 周期ループ
引数: `--registry URI` / `--silkit-config FILE` / `--xcp-transport tcp|udp`（既定 tcp） / `--xcp-port N`

```c
ctrl_init();
xcp_if_init(use_tcp, port);          // XCP サーバ起動（受信・送信スレッドが立つ）
can_io_init(registry, "Vecu", config);
while (g_run) {                      // 10ms ごと（CLOCK_MONOTONIC の絶対時刻で待つ）
    can_io_get_inputs(&g_speed_meas, &g_speed_target);  // ① CAN の受信値を RAM 変数へ
    ctrl_step();                                         // ② 制御演算
    can_io_send_duty(g_duty);                            // ③ CAN へ出力
    xcp_if_event_10ms();                                 // ④ DAQ のサンプリング点
    clock_nanosleep(..., TIMER_ABSTIME, &next, NULL);    // 絶対時刻で待つので遅れが溜まらない
}
```
- ①〜④の順番が大事です。④ は更新が**全部終わったあと**なので、DAQ は 1 周期分そろった値を取ります。
- ポーリング（05 章）は ④ を使いません。受信スレッドが勝手に RAM を読みます。

### `app/ctrl.c` — 制御ロジック（XCP も SIL Kit も知らない）
| 関数 / 変数 | 役割 |
|---|---|
| `void ctrl_init(void)` | `g_ctrl_state` を 0 にする |
| `void ctrl_step(void)` | `g_speed_target - g_speed_meas` から PI 演算し、`g_duty`（0〜100%）を更新。積分は 0〜100 でクランプ（アンチワインドアップ）。`task_counter++` |
| `g_speed_meas` `g_speed_target` `g_duty` | 入出力。**グローバル**なのは、A2L に固定アドレスを書くため |
| `g_kp` `g_ki` | ゲイン。A2L では **CHARACTERISTIC**（書き込み可、10 章） |
| `ctrl_state_t g_ctrl_state` | `integrator` / `error` / `task_counter` の構造体。A2L では `g_ctrl_state.integrator` のようにメンバ単位 |

### `io/can_io.c` — SIL Kit の仮想 CAN（C API を使う唯一の場所）
| 関数 | 役割 |
|---|---|
| `bool can_io_init(registry_uri, participant_name, config_path)` | 設定を読み、`SilKit_Participant_Create` → `CanController_Create("CAN1","CAN1")` → 受信ハンドラ登録 → `Start`。失敗は `false` |
| `bool can_io_get_inputs(float *speed, float *target)` | 最新の受信値を返す。受信したことがなければ前回値のまま。**mutex** で保護 |
| `bool can_io_send_duty(float duty)` | DBC 由来の `vecu_plant_vecu_cmd_pack()` で 8 バイトを作って送信 |
| `void can_io_shutdown(void)` | 参加者を破棄 |
| `static on_frame(...)` | **SIL Kit のスレッド**から呼ばれる受信コールバック。ID で `PlantStatus` / `TargetCmd` を判別し、`..._unpack()` して内部バッファへ |

- スレッドが 2 つ関わります（SIL Kit の受信スレッド / main）。受け渡しは mutex 内のバッファ 1 か所だけ。
- 物理値変換は cantools 生成の `vecu_plant_..._decode()` / `_encode()` を使い、`*0.01` などを手で書きません。

### `xcp/xcp_if.c` — XCPlite との接続（XCP を知る唯一の場所）
| 関数 | 役割 |
|---|---|
| `bool xcp_if_init(bool use_tcp, uint16_t port)` | `XcpInit("vecu","EPK_0001",XCP_MODE_LOCAL)` → `XcpEthServerInit(0.0.0.0, port, use_tcp, 32KB キュー)` → `XcpCreateEvent("task_10ms", 10ms)`。**受信スレッドと送信スレッドはここで立つ** |
| `void xcp_if_event_10ms(void)` | `XcpEvent(event)`。DAQ 設定済みの変数をキューへ積む。**ポーリングには不要** |
| `void xcp_if_shutdown(void)` | サーバ停止 |

---

## 2. Plant（Python）

### `model.py` — `MotorModel`（SIL Kit を知らない純粋モデル）
```python
@dataclass
class MotorModel:  gain=30.0 [rpm/%], tau=0.5 [s], load=0.0 [rpm], speed=0.0 [rpm]
    def step(self, duty_percent, dt) -> float   # tau·d(speed)/dt = gain·duty − load − speed
```
`step()` は duty を 0〜100 にクランプし、オイラー法で 1 ステップ進め、速度（下限 0）を返します。

### `silkit_capi.py` — `CanNode`（SIL Kit C API の ctypes ラッパ。このサンプルで唯一の「自作の基盤」）
| メソッド | 役割 |
|---|---|
| `CanNode(registry_uri, name, network="CAN1", lib_path=...)` | `libSilKit.so` を読み込み、参加者と CAN コントローラを作る。失敗は `SilKitError` |
| `on_frame(callback)` | `callback(can_id: int, data: bytes)` を受信ごとに呼ぶ（**SIL Kit のスレッドから**） |
| `start()` | コントローラ開始 |
| `send(can_id, data)` | 標準フレームを送信 |
| `close()` | 参加者を破棄 |
- 構造体は `Can.h` と同じ配置です（ヘッダ 32 バイト + `id` `flags` `dlc` … `data`）。`SilKit_CanFrame` の struct ID `0x534B010101000000` を先頭に入れます。
- コールバックオブジェクトを `self._handler` に保持するのは、**Python に GC されると落ちる**ためです。

### `participant.py` — `PlantParticipant`（テストから使う操作 API）
| メンバ | 役割 |
|---|---|
| `PlantParticipant(registry_uri, name="Plant", model=None)` | DBC を読み、`CanNode` を作って開始 |
| `set_target(rpm)` | 目標速度を設定（次の `TargetCmd` で VECU に届く） |
| `set_load(rpm)` | 外乱（負荷）を設定 |
| `speed` / `last_duty` / `steps` | 現在速度 / 最後に受けた duty / 進めたステップ数 |
| `close()` | 切断 |
| `_on_frame(can_id, data)` | `VecuCmd`(0x100) を受けたら `model.step(duty, 10ms)` し、`PlantStatus` と `TargetCmd` を返す |

**ペースを作るのは VECU**です。Plant は duty を受け取るたびに 1 ステップ進めます（Plant 自身は時計を持ちません）。

### `__main__.py` — 手動実行
`PYTHONPATH=plant/src python -u -m plant --target 1000 [--load 0] [--registry URI]`（`-u` は出力を即表示）

---

## 3. テスト基盤（Python）

### `helpers/a2l.py`
| 名前 | 役割 |
|---|---|
| `Symbol` | `name, address, ext, a2l_type, kind` と、導出プロパティ `fmt`（struct 形式）、`daq_type`（pyXCP 型名）、`size` |
| `A2lSymbols(path)` | `pya2l.import_a2l` で A2L を読み、`MEASUREMENT` と `CHARACTERISTIC` を名前の辞書にする。`s["g_kp"]` / `"g_kp" in s` |

型対応: `FLOAT32_IEEE→"<f"/F32`, `ULONG→"<I"/U32` など（x86 なのでリトルエンディアン）。

### `helpers/xcp_client.py` — `XcpClient`
| メソッド | XCP コマンド | 役割 |
|---|---|---|
| `XcpClient(symbols, host, port, protocol)` | — | pyXCP の設定を dict で作る。`protocol` は `"TCP"`（既定）/ `"UDP"` |
| `connect()` | `CONNECT` | トランスポートを開いて接続。`slaveProperties` を返す |
| `close()` | `DISCONNECT` | 切断とソケットのクローズ |
| `read(name)` | `SHORT_UPLOAD` | 名前 → 番地・型 → 1 回読む |
| `write(name, value)` | `SET_MTA` + `DOWNLOAD` | **CHARACTERISTIC のみ**。MEASUREMENT は `PermissionError` |
| `poll(names, seconds, interval=0.0)` | `SHORT_UPLOAD` を繰り返し | `[(マスタ時刻[s], [値…])]` を返す |
| `measure(names, seconds, event=0)` | `ALLOC_DAQ`…`START_STOP_SYNCH` | DAQ で計測。`[(ECU タイムスタンプ, [値…])]` を返す |
| `_Collector` | — | DAQ の受信コールバックでサンプルをためる内部クラス。**pyXCP は Master 生成時にしかポリシーを受け取れない**ため、`configure()` で DAQ リストだけ差し替えて使い回している |

### `conftest.py` — fixture（`session` スコープ）と起動順
```
registry ─▶ vecu ─▶ plant ─▶ (テスト)          symbols ─▶ xcp(接続)
```
| fixture | 役割 |
|---|---|
| `registry` | `sil-kit-registry` を起動 |
| `vecu` | `build/vecu/vecu` を起動（`--xcp-transport` を渡す）。ログは `build/reports/vecu.log` |
| `plant` | `PlantParticipant` を in-process で作る |
| `fresh_plant` | テスト前に目標 0・外乱 0 に戻し、2.5 秒待つ（関数スコープ） |
| `xcp` | `XcpClient` を接続して返す（`--xcp-transport` に追従） |
| `symbols` `a2l_path` `elf_path` `report_dir` | パス類と A2L |
| オプション `--xcp-transport tcp\|udp`（既定 tcp） | VECU と pyXCP の両方に効く |

---

## 4. ビルド（CMake）
| ファイル | 役割 |
|---|---|
| `cmake/FetchXCPlite.cmake` | XCPlite をタグ固定で取得。`OPTION_CAL_SEGMENTS_ABS` で「絶対アドレス = 拡張 0」に合わせる |
| `cmake/DbcCodegen.cmake` | `cantools generate_c_source` で `build/generated/vecu_plant.c/.h` を作り、`dbc_codec` ライブラリにする |
| `cmake/A2lGen.cmake` | **`add_a2l_generation(target template output MEASUREMENTS … CHARACTERISTICS …)`**。リンク後に a2ltool を呼ぶ |
| `vecu/CMakeLists.txt` | 計測対象の**名前を並べる**場所 |

```cmake
add_a2l_generation(vecu ${CMAKE_CURRENT_SOURCE_DIR}/a2l/template.a2l ${CMAKE_BINARY_DIR}/vecu.a2l
  MEASUREMENTS g_speed_meas g_speed_target g_duty
               g_ctrl_state.integrator g_ctrl_state.error g_ctrl_state.task_counter
  CHARACTERISTICS g_kp g_ki)
```

## 5. 呼び出しの関係（1 回の `read("g_kp")` を追う）
```
test_03_ram_read ─▶ XcpClient.read("g_kp")
   ├ A2lSymbols["g_kp"]         → 番地 0x22014, FLOAT32 ("<f", 4 バイト)
   ├ master.shortUpload(4, 0x22014, 0)  ── TCP（既定）/UDP ──▶ VECU の受信スレッド
   │                                                    └ ベース+0x22014 を memcpy
   └ struct.unpack("<f", 応答)  → 0.02
```
通信の中身は [04 章](04_xcp_ram_read.md)、スレッドの動きは [07 章](07_daq.md) と [05 章](05_polling.md) を参照。
