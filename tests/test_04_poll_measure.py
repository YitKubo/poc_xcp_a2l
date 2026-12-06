"""04: ポーリング計測。マスタが 10ms ごとに SHORT_UPLOAD で取りに行き、CSV に残す。"""
import csv


def test_poll_samples_and_csv(xcp, fresh_plant, report_dir):
    fresh_plant.set_target(500.0)
    rows = xcp.poll(["g_speed_meas", "g_duty"], seconds=1.0, interval=0.010)

    assert 60 <= len(rows) <= 120, f"10ms 間隔なら 1 秒で 100 弱のはず: {len(rows)}"
    times = [t for t, _ in rows]
    assert times == sorted(times), "時刻は単調に増える"
    assert rows[-1][1][0] > rows[0][1][0], "目標 500rpm に向けて速度が上がっていく"

    with open(report_dir / "poll_04.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["master_time_s", "g_speed_meas", "g_duty"])
        for t, values in rows:
            w.writerow([f"{t:.4f}", *values])
