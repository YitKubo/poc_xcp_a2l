"""06: 閉ループの判定。XCP で測ったデータで、制御が仕様どおりか合否を出す。"""
import time

import numpy as np
import pytest

TARGET = 1000.0


def _speeds(rows):
    return np.array([values[0] for _, values in rows])


def test_step_response(xcp, fresh_plant):
    fresh_plant.set_target(TARGET)
    speeds = _speeds(xcp.measure(["g_speed_meas"], seconds=5.0))

    assert speeds.max() < TARGET * 1.15, "オーバーシュートは 15% 未満"
    assert np.mean(speeds[-100:]) == pytest.approx(TARGET, rel=0.01), "最後の 1 秒は目標の ±1% 以内"


def test_disturbance_rejection(xcp, fresh_plant):
    fresh_plant.set_target(TARGET)
    time.sleep(4.0)  # 整定させる
    fresh_plant.set_load(300.0)  # 外乱を加える
    speeds = _speeds(xcp.measure(["g_speed_meas"], seconds=5.0))

    assert speeds.min() < TARGET * 0.99, "外乱で一度は速度が落ちる"
    assert np.mean(speeds[-100:]) == pytest.approx(TARGET, rel=0.01), "積分項で目標に戻る"
