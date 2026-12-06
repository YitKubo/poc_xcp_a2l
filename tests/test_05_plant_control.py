"""05: プラント（Python）を操作すると、CAN 経由で VECU の RAM に反映される。"""
import time

import pytest


def test_target_reaches_vecu(xcp, fresh_plant):
    fresh_plant.set_target(800.0)
    time.sleep(0.3)
    assert xcp.read("g_speed_target") == pytest.approx(800.0, abs=0.1)


def test_vecu_duty_reaches_plant(xcp, fresh_plant):
    fresh_plant.set_target(800.0)
    time.sleep(0.5)
    assert xcp.read("g_duty") == pytest.approx(fresh_plant.last_duty, abs=1.0)
    assert fresh_plant.last_duty > 0
