"""06: 閉ループの判定。XCP（ポーリング）で測ったデータで、制御が仕様どおりか合否を出す。

ゆっくり変わる速度の評価なので、10ms 間隔のポーリングで十分。
（周期に厳密に同期した値が必要なときは DAQ を使う: 07 章）
"""
import time

import numpy as np
import pytest

TARGET = 1000.0
POLL_S = 0.010


def _speeds(rows):
    """(時刻, 値) の列 -> 速度の配列と、最後の 1 秒分の平均"""
    t = np.array([t for t, _ in rows])
    v = np.array([values[0] for _, values in rows])
    return v, v[t >= t[-1] - 1.0].mean()


def test_step_response(xcp, fresh_plant):
    fresh_plant.set_target(TARGET)
    speeds, last_1s = _speeds(xcp.poll(["g_speed_meas"], seconds=5.0, interval=POLL_S))

    assert speeds.max() < TARGET * 1.15, "オーバーシュートは 15% 未満"
    assert last_1s == pytest.approx(TARGET, rel=0.01), "最後の 1 秒は目標の ±1% 以内"


def test_disturbance_rejection(xcp, fresh_plant):
    fresh_plant.set_target(TARGET)
    time.sleep(4.0)  # 整定させる
    fresh_plant.set_load(300.0)  # 外乱を加える
    speeds, last_1s = _speeds(xcp.poll(["g_speed_meas"], seconds=5.0, interval=POLL_S))

    assert speeds.min() < TARGET * 0.99, "外乱で一度は速度が落ちる"
    assert last_1s == pytest.approx(TARGET, rel=0.01), "積分項で目標に戻る"
