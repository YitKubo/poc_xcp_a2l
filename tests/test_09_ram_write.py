"""09: RAM ライト（適合）。パラメータを XCP で書き換えて、挙動が変わることを確かめる。"""
import time

import numpy as np
import pytest

TARGET = 1000.0


@pytest.fixture
def restore_params(xcp):
    """テスト後に必ず元の値へ戻す（他のテストへ影響を残さない）。"""
    saved = {n: xcp.read(n) for n in ("g_kp", "g_ki")}
    yield
    for n, v in saved.items():
        xcp.write(n, v)


def test_write_and_read_back(xcp, restore_params):
    xcp.write("g_kp", 0.05)
    assert xcp.read("g_kp") == pytest.approx(0.05)


def test_measurement_is_read_only(xcp):
    with pytest.raises(PermissionError):
        xcp.write("g_duty", 50.0)


def test_ki_zero_loses_disturbance_rejection(xcp, fresh_plant, restore_params):
    """積分ゲイン 0 にすると、外乱後に目標へ戻れない（06 章の test_disturbance と対比）。"""
    fresh_plant.set_target(TARGET)
    time.sleep(4.0)                       # 整定させる
    xcp.write("g_ki", 0.0)                # 積分を止める（RAM を書き換える）
    fresh_plant.set_load(300.0)           # 外乱
    rows = xcp.poll(["g_speed_meas"], seconds=4.0, interval=0.010)
    last = np.mean([v[0] for t, v in rows if t >= rows[-1][0] - 1.0])
    assert last < TARGET * 0.95, f"積分なしなら目標に戻らないはず: {last:.0f} rpm"
