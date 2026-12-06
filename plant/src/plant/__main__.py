"""手動実行用: python -m plant --target 1000"""
import argparse
import time

from .participant import PlantParticipant


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--registry", default="silkit://localhost:8501")
    ap.add_argument("--target", type=float, default=1000.0, help="目標速度 [rpm]")
    ap.add_argument("--load", type=float, default=0.0, help="外乱 [rpm]")
    a = ap.parse_args()
    p = PlantParticipant(a.registry)
    p.set_target(a.target)
    p.set_load(a.load)
    try:
        while True:
            time.sleep(0.5)
            print(f"speed={p.speed:7.1f} rpm  duty={p.last_duty:5.1f} %  steps={p.steps}")
    except KeyboardInterrupt:
        p.close()


main()
