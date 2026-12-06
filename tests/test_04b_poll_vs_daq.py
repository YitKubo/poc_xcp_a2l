"""04b: ポーリング（SHORT_UPLOAD の繰り返し）と DAQ を同じ変数で比べる。

task_counter は 10ms ごとに必ず +1 される。だから「連続サンプルの差」を見れば、
取りこぼし（差が 2 以上）や重複（差が 0）が分かる。
"""
import csv
from collections import Counter

NAME = "g_ctrl_state.task_counter"


def _deltas(counters):
    return [b - a for a, b in zip(counters, counters[1:])]


def test_daq_is_regular_but_polling_is_not(xcp, fresh_plant, report_dir):
    daq = xcp.measure([NAME], seconds=1.0)
    poll_fast = xcp.poll([NAME], seconds=1.0)                  # 全力で読み続ける
    poll_10ms = xcp.poll([NAME], seconds=1.0, interval=0.010)  # 10ms ごとに読む（つもり）

    d_daq = _deltas([v[0] for _, v in daq])
    d_fast = _deltas([v[0] for _, v in poll_fast])
    d_10ms = _deltas([v[0] for _, v in poll_10ms])

    summary = {
        "DAQ": (len(daq), Counter(d_daq)),
        "poll(全力)": (len(poll_fast), Counter(d_fast)),
        "poll(10ms)": (len(poll_10ms), Counter(d_10ms)),
    }
    with open(report_dir / "poll_vs_daq_04b.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["method", "samples", "delta0_duplicate", "delta1_ok", "delta2plus_missed"])
        for name, (n, c) in summary.items():
            w.writerow([name, n, c[0], c[1], sum(v for k, v in c.items() if k >= 2)])

    # DAQ: ECU のイベントで取るので、毎回ちょうど +1（重複も取りこぼしもない）
    assert 80 <= len(daq) <= 120
    assert set(d_daq) == {1}, f"DAQ の差分が不規則: {Counter(d_daq)}"

    # 全力ポーリング: 10ms の更新より速く読めるので、同じ値の読み直しだらけになる
    assert len(poll_fast) > 3 * len(daq)
    assert Counter(d_fast)[0] > len(d_fast) / 2

    # 10ms ポーリング: マスタの時計で取るので、10ms タスクとは同期しない。
    # 差分が揺れるかどうかは環境次第なので、判定はせず CSV に残すだけにする。
