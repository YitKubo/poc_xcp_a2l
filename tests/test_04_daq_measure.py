"""04: DAQ（周期計測）で RAM を 10ms ごとに取り、CSV に保存する。"""
import csv


def test_daq_sample_count_and_csv(xcp, fresh_plant, report_dir):
    fresh_plant.set_target(500.0)
    rows = xcp.measure(["g_speed_meas", "g_duty"], seconds=1.0)

    assert 80 <= len(rows) <= 120, f"1 秒で約 100 サンプルのはず: {len(rows)}"

    with open(report_dir / "daq_04.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["timestamp", "g_speed_meas", "g_duty"])
        for ts, values in rows:
            w.writerow([ts, *values])
