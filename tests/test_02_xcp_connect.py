"""02: XCP の CONNECT が通り、スレーブの能力が読めること。"""


def test_connect_properties(xcp):
    props = xcp.master.slaveProperties
    assert props.maxCto > 0 and props.maxDto > 0
    assert props.supportsDaq


def test_status_is_alive(xcp):
    status = xcp.master.getStatus()
    assert status is not None
