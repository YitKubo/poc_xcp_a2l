"""SIL Kit 公式 C API (libSilKit.so) の最小の ctypes ラッパ。

SIL Kit には公式の Python バインディングが無いため、CAN 通信に必要な関数だけ呼ぶ。
構造体のレイアウトは silkit/capi/Can.h に合わせている（ヘッダ 32 バイト + 各フィールド）。
"""
import ctypes as C
import os

_LIB_DEFAULT = os.path.join(os.environ.get("SILKIT_DIR", "/opt/silkit"), "SilKit/lib/libSilKit.so")

CAN_FRAME_STRUCT_ID = 0x534B010101000000  # SilKit_CanFrame_STRUCT_VERSION
DIRECTION_RECEIVE = 2


class _Header(C.Structure):
    _fields_ = [("id", C.c_uint64), ("reserved", C.c_uint64 * 3)]


class _ByteVector(C.Structure):
    _fields_ = [("data", C.c_void_p), ("size", C.c_size_t)]


class _CanFrame(C.Structure):
    _fields_ = [("header", _Header), ("id", C.c_uint32), ("flags", C.c_int32),
                ("dlc", C.c_uint16), ("sdt", C.c_uint8), ("vcid", C.c_uint8),
                ("af", C.c_uint32), ("data", _ByteVector)]


class _CanFrameEvent(C.Structure):
    _fields_ = [("header", _Header), ("timestamp", C.c_uint64),
                ("frame", C.POINTER(_CanFrame)), ("direction", C.c_uint8),
                ("userContext", C.c_void_p)]


_FRAME_HANDLER = C.CFUNCTYPE(None, C.c_void_p, C.c_void_p, C.POINTER(_CanFrameEvent))


class SilKitError(RuntimeError):
    pass


class CanNode:
    """SIL Kit の参加者 1 つ + CAN コントローラ 1 つ。"""

    def __init__(self, registry_uri: str, name: str, network: str = "CAN1", lib_path: str = _LIB_DEFAULT):
        self._lib = C.CDLL(lib_path)
        self._lib.SilKit_GetLastErrorString.restype = C.c_char_p
        self._participant = C.c_void_p()
        self._controller = C.c_void_p()
        self._handler = None  # GC されないよう保持する

        cfg = C.c_void_p()
        self._check(self._lib.SilKit_ParticipantConfiguration_FromString(C.byref(cfg), b""))
        self._check(self._lib.SilKit_Participant_Create(
            C.byref(self._participant), cfg, name.encode(), registry_uri.encode()))
        self._check(self._lib.SilKit_CanController_Create(
            C.byref(self._controller), self._participant, b"CAN1", network.encode()))
        self._check(self._lib.SilKit_CanController_SetBaudRate(self._controller, 500000, 0, 0))

    def _check(self, rc: int) -> None:
        if rc != 0:
            raise SilKitError(self._lib.SilKit_GetLastErrorString().decode())

    def on_frame(self, callback) -> None:
        """callback(can_id: int, data: bytes) を受信ごとに呼ぶ（SIL Kit のスレッドから）。"""
        def _handler(_ctx, _ctrl, ev):
            f = ev.contents.frame.contents
            callback(f.id, C.string_at(f.data.data, f.data.size))
        self._handler = _FRAME_HANDLER(_handler)
        hid = C.c_uint32()
        self._check(self._lib.SilKit_CanController_AddFrameHandler(
            self._controller, None, self._handler, DIRECTION_RECEIVE, C.byref(hid)))

    def start(self) -> None:
        self._check(self._lib.SilKit_CanController_Start(self._controller))

    def send(self, can_id: int, data: bytes) -> None:
        buf = C.create_string_buffer(data, len(data))
        f = _CanFrame()
        f.header.id = CAN_FRAME_STRUCT_ID
        f.id, f.flags, f.dlc = can_id, 0, len(data)
        f.data.data, f.data.size = C.cast(buf, C.c_void_p), len(data)
        self._check(self._lib.SilKit_CanController_SendFrame(self._controller, C.byref(f), None))

    def close(self) -> None:
        if self._participant:
            self._lib.SilKit_Participant_Destroy(self._participant)
            self._participant = C.c_void_p()
