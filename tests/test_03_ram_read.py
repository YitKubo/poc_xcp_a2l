"""03: A2L で引いたアドレスを SHORT_UPLOAD して、VECU の RAM を読む。"""
import time

import pytest


def test_read_parameters(xcp):
    assert xcp.read("g_kp") == pytest.approx(0.02)
    assert xcp.read("g_ki") == pytest.approx(0.10)


def test_task_counter_increases_at_100hz(xcp):
    c0 = xcp.read("g_ctrl_state.task_counter")
    time.sleep(1.0)
    c1 = xcp.read("g_ctrl_state.task_counter")
    assert 80 <= c1 - c0 <= 120  # 10ms 周期なら 1 秒で約 100 回
