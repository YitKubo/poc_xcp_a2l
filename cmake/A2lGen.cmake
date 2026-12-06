# ビルド時に A2L を生成する関数。
#   ELF のデバッグ情報 (DWARF) から変数のアドレスと型を a2ltool が読み取り、
#   ひな形 A2L に MEASUREMENT / CHARACTERISTIC を追加する。手書きのアドレス表は作らない。
find_program(A2LTOOL a2ltool REQUIRED)

function(add_a2l_generation target template output)
  # 引数: MEASUREMENTS <var>...  CHARACTERISTICS <var>...（構造体メンバは g_x.member と書く）
  cmake_parse_arguments(A "" "" "MEASUREMENTS;CHARACTERISTICS" ${ARGN})
  set(args ${template} --elffile $<TARGET_FILE:${target}>)
  foreach(m ${A_MEASUREMENTS})
    list(APPEND args --measurement ${m})
  endforeach()
  foreach(c ${A_CHARACTERISTICS})
    list(APPEND args --characteristic ${c})
  endforeach()
  list(APPEND args --check --output ${output})
  add_custom_command(TARGET ${target} POST_BUILD
    COMMAND ${A2LTOOL} ${args}
    COMMENT "a2ltool: ELF -> ${output}"
    VERBATIM)
endfunction()
