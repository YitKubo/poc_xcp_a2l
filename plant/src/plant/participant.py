"""プラントを SIL Kit の参加者として動かすアダプタ。

VECU から duty (CAN 0x100) を受けるたびにモデルを 1 ステップ進め、
速度 (0x200) と目標速度 (0x300) を返す。信号の定義は DBC が唯一の正。
"""
import threading
from pathlib import Path

import cantools

from .model import MotorModel
from .silkit_capi import CanNode

DBC_PATH = Path(__file__).resolve().parents[3] / "interfaces" / "vecu_plant.dbc"
STEP_S = 0.010


class PlantParticipant:
    def __init__(self, registry_uri: str = "silkit://localhost:8501", name: str = "Plant",
                 model: MotorModel | None = None):
        self.model = model or MotorModel()
        self.target_rpm = 0.0
        self.last_duty = 0.0
        self.steps = 0
        self._lock = threading.Lock()
        self._db = cantools.database.load_file(str(DBC_PATH))
        self._cmd = self._db.get_message_by_name("VecuCmd")
        self._status = self._db.get_message_by_name("PlantStatus")
        self._target = self._db.get_message_by_name("TargetCmd")
        self._node = CanNode(registry_uri, name)
        self._node.on_frame(self._on_frame)
        self._node.start()

    # --- テストや CLI から使う操作 API ---
    def set_target(self, rpm: float) -> None:
        with self._lock:
            self.target_rpm = rpm

    def set_load(self, rpm: float) -> None:
        with self._lock:
            self.model.load = rpm

    @property
    def speed(self) -> float:
        with self._lock:
            return self.model.speed

    def close(self) -> None:
        self._node.close()

    # --- SIL Kit 受信 ---
    def _on_frame(self, can_id: int, data: bytes) -> None:
        if can_id != self._cmd.frame_id:
            return
        duty = self._cmd.decode(data)["Duty"]
        with self._lock:
            self.last_duty = duty
            speed = self.model.step(duty, STEP_S)
            target = self.target_rpm
            self.steps += 1
        self._node.send(self._status.frame_id, self._status.encode({"SpeedMeas": speed}))
        self._node.send(self._target.frame_id, self._target.encode({"TargetSpeed": target}))
