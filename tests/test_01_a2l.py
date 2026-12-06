"""01: ビルドで生成された A2L が、ELF の実際のシンボルアドレスと一致しているか。"""
import pytest
from elftools.elf.elffile import ELFFile

TOP_LEVEL = ["g_speed_meas", "g_speed_target", "g_duty", "g_kp", "g_ki"]
STRUCT_MEMBERS = ["g_ctrl_state.integrator", "g_ctrl_state.error", "g_ctrl_state.task_counter"]


@pytest.fixture(scope="module")
def elf_symbols(elf_path):
    with open(elf_path, "rb") as f:
        symtab = ELFFile(f).get_section_by_name(".symtab")
        return {s.name: (s["st_value"], s["st_size"]) for s in symtab.iter_symbols()}


def test_a2l_is_generated(a2l_path):
    assert a2l_path.exists() and a2l_path.stat().st_size > 0


@pytest.mark.parametrize("name", TOP_LEVEL)
def test_address_matches_elf(symbols, elf_symbols, name):
    assert symbols[name].address == elf_symbols[name][0]


@pytest.mark.parametrize("name", STRUCT_MEMBERS)
def test_struct_member_is_inside_struct(symbols, elf_symbols, name):
    base, size = elf_symbols["g_ctrl_state"]
    assert base <= symbols[name].address < base + size


def test_kinds(symbols):
    assert symbols["g_speed_meas"].kind == "MEASUREMENT"
    assert symbols["g_kp"].kind == "CHARACTERISTIC"
