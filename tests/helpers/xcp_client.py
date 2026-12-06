"""pyXCP をテストから使いやすくする小さなヘルパ。名前で RAM を読む / DAQ で計測する。"""
import struct
import time

from pyxcp import Master
from pyxcp.config import create_application_from_config, set_application
from pyxcp.daq_stim import DaqList, DaqOnlinePolicy, DaqProcessor

from .a2l import A2lSymbols


class _Collector(DaqOnlinePolicy):
    """DAQ で届いたサンプルをメモリに貯めるポリシー。"""

    def __init__(self):
        super().__init__([])
        self.rows = []

    def configure(self, daq_lists):
        """計測のたびに DAQ リストを差し替える（Master は接続時にポリシーを受け取るため）。"""
        DaqProcessor.__init__(self, daq_lists)
        self.rows = []

    def initialize(self):
        pass

    def finalize(self):
        pass

    def on_daq_list(self, daq_list, timestamp0, timestamp1, payload):
        self.rows.append((timestamp0, list(payload)))


class XcpClient:
    def __init__(self, symbols: A2lSymbols, host="localhost", port=5555, protocol="TCP"):
        self.symbols = symbols
        cfg = {"Transport": {"Eth": {"host": host, "port": port, "protocol": protocol, "ipv6": False}}}
        self._app = create_application_from_config(cfg)
        set_application(self._app)
        self._policy = _Collector()
        self.master: Master | None = None

    def connect(self):
        self.master = Master("eth", config=self._app, policy=self._policy)
        self.master.__enter__()  # トランスポート（UDP/TCP ソケット）を開く
        self.master.connect()
        return self.master.slaveProperties

    def close(self):
        if self.master:
            try:
                self.master.disconnect()
            finally:
                self.master.__exit__(None, None, None)
                self.master = None

    # --- RAM リード（SHORT_UPLOAD）---
    def read(self, name: str):
        s = self.symbols[name]
        raw = bytes(self.master.shortUpload(s.size, s.address, s.ext))
        return struct.unpack(s.fmt, raw)[0]

    # --- RAM ライト（適合）。パラメータ（CHARACTERISTIC）だけ許可する ---
    def write(self, name: str, value) -> None:
        s = self.symbols[name]
        if s.kind != "CHARACTERISTIC":
            raise PermissionError(f"{name} は MEASUREMENT なので書き込めない（観測専用）")
        self.master.setMta(s.address, s.ext)                     # 書き込み先を設定
        self.master.download(struct.pack(s.fmt, value))          # DOWNLOAD

    # --- ポーリング計測（SHORT_UPLOAD の繰り返し。マスタが取りに行く）---
    def poll(self, names: list[str], seconds: float, interval: float = 0.0):
        """interval=0 なら全力で読み続ける。戻り値は (マスタ側の時刻[s], [値...]) のリスト。"""
        rows = []
        t0 = time.perf_counter()
        while (now := time.perf_counter()) - t0 < seconds:
            rows.append((now - t0, [self.read(n) for n in names]))
            if interval:
                time.sleep(interval)
        return rows

    # --- DAQ 計測（イベント 0 = 10ms タスク）---
    def measure(self, names: list[str], seconds: float, event: int = 0):
        syms = [self.symbols[n] for n in names]
        daq = DaqList("meas", event, False, True, [(s.name, s.address, s.ext, s.daq_type) for s in syms])
        policy = self._policy
        policy.configure([daq])
        policy.set_master(self.master)
        policy.setup()
        policy.start()
        time.sleep(seconds)
        policy.stop()
        time.sleep(0.2)  # 残りのパケットを受け切る
        self.master.freeDaq()
        return policy.rows
