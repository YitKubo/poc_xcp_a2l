"""A2L を名前引きするだけの薄いラッパ（パースは OSS の pya2l）。"""
from dataclasses import dataclass
from pathlib import Path

from pya2l import import_a2l, model

# A2L のデータ型 -> (struct フォーマット, pyXCP DAQ の型名)。ECU は x86 なのでリトルエンディアン
_TYPES = {
    "FLOAT32_IEEE": ("<f", "F32"), "FLOAT64_IEEE": ("<d", "F64"),
    "UBYTE": ("<B", "U8"), "SBYTE": ("<b", "S8"),
    "UWORD": ("<H", "U16"), "SWORD": ("<h", "S16"),
    "ULONG": ("<I", "U32"), "SLONG": ("<i", "S32"),
}


@dataclass(frozen=True)
class Symbol:
    name: str
    address: int      # 実行ファイルのロードアドレスからのオフセット
    ext: int          # アドレス拡張（このサンプルでは 0 = 絶対アドレス）
    a2l_type: str
    kind: str         # "MEASUREMENT" or "CHARACTERISTIC"

    @property
    def fmt(self) -> str:
        return _TYPES[self.a2l_type][0]

    @property
    def daq_type(self) -> str:
        return _TYPES[self.a2l_type][1]

    @property
    def size(self) -> int:
        import struct
        return struct.calcsize(self.fmt)


class A2lSymbols:
    def __init__(self, path: Path):
        session = import_a2l(str(path), in_memory=True, progress_bar=False, loglevel="ERROR")
        self.symbols: dict[str, Symbol] = {}
        for m in session.query(model.Measurement):
            ext = m.ecu_address_extension.extension if m.ecu_address_extension else 0
            self.symbols[m.name] = Symbol(m.name, m.ecu_address.address, ext, m.datatype, "MEASUREMENT")
        layouts = {rl.name: rl.fnc_values.datatype for rl in session.query(model.RecordLayout)}
        for c in session.query(model.Characteristic):
            self.symbols[c.name] = Symbol(c.name, c.address, 0, layouts[c.deposit], "CHARACTERISTIC")

    def __getitem__(self, name: str) -> Symbol:
        return self.symbols[name]

    def __contains__(self, name: str) -> bool:
        return name in self.symbols
