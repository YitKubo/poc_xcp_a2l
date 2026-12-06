"""DC モータの 1 次遅れモデル。SIL Kit も CAN も知らない純粋な Python。

    tau * d(speed)/dt = gain * duty - load - speed
"""
from dataclasses import dataclass


@dataclass
class MotorModel:
    gain: float = 30.0   # [rpm/%] duty 1% あたりの定常速度
    tau: float = 0.5     # [s] 時定数
    load: float = 0.0    # [rpm] 外乱（負荷）。定常速度をこの分だけ下げる
    speed: float = 0.0   # [rpm] 状態

    def step(self, duty_percent: float, dt: float) -> float:
        duty = min(max(duty_percent, 0.0), 100.0)
        self.speed += dt * (self.gain * duty - self.load - self.speed) / self.tau
        self.speed = max(self.speed, 0.0)
        return self.speed
