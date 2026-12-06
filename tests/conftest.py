"""SILS 一式（registry / VECU / プラント / XCP マスタ）を pytest の fixture として起動する。"""
import os
import shutil
import subprocess
import time
from pathlib import Path

import pytest

from helpers.a2l import A2lSymbols
from helpers.xcp_client import XcpClient
from plant.participant import PlantParticipant

ROOT = Path(__file__).resolve().parents[1]
BUILD = Path(os.environ.get("BUILD_DIR", ROOT / "build"))
REGISTRY_URI = "silkit://localhost:8501"
XCP_PORT = 5555


def pytest_addoption(parser):
    parser.addoption("--xcp-transport", default="tcp", choices=["tcp", "udp"],
                     help="XCP on Ethernet のトランスポート（VECU と pyXCP の両方に効く）")


@pytest.fixture(scope="session")
def xcp_transport(request):
    return request.config.getoption("--xcp-transport")


@pytest.fixture(scope="session")
def report_dir():
    d = BUILD / "reports"
    d.mkdir(parents=True, exist_ok=True)
    return d


@pytest.fixture(scope="session")
def a2l_path():
    return BUILD / "vecu.a2l"


@pytest.fixture(scope="session")
def elf_path():
    return BUILD / "vecu" / "vecu"


@pytest.fixture(scope="session")
def symbols(a2l_path):
    return A2lSymbols(a2l_path)


@pytest.fixture(scope="session")
def registry():
    proc = subprocess.Popen(["sil-kit-registry", "--listen-uri", "silkit://127.0.0.1:8501"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    yield REGISTRY_URI
    proc.terminate()
    proc.wait(timeout=5)


@pytest.fixture(scope="session")
def vecu(registry, elf_path, xcp_transport, report_dir):
    log = open(report_dir / "vecu.log", "w")
    proc = subprocess.Popen(
        [str(elf_path), "--registry", registry, "--xcp-transport", xcp_transport, "--xcp-port", str(XCP_PORT)],
        stdout=log, stderr=subprocess.STDOUT)
    time.sleep(1.5)
    assert proc.poll() is None, f"VECU が起動直後に終了した。{report_dir / 'vecu.log'} を見る"
    yield proc
    proc.terminate()
    proc.wait(timeout=5)
    log.close()


@pytest.fixture(scope="session")
def plant(registry, vecu):
    p = PlantParticipant(registry)
    time.sleep(0.5)
    yield p
    p.close()


@pytest.fixture(autouse=False)
def fresh_plant(plant):
    """各テストの前にプラントを初期状態へ戻す（目標 0、外乱 0）。"""
    plant.set_target(0.0)
    plant.set_load(0.0)
    time.sleep(2.5)  # 速度が 0 に戻るのを待つ
    return plant


@pytest.fixture(scope="session")
def xcp(vecu, symbols, xcp_transport):
    client = XcpClient(symbols, port=XCP_PORT, protocol=xcp_transport.upper())
    client.connect()
    yield client
    client.close()
