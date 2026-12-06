# XCPlite（ASAM XCP の OSS スレーブ実装）をタグ固定で取り込む。
# 差し替えるときは GIT_TAG を変えるか、このファイルごと別実装に置き換える。
include(FetchContent)
set(XCPLITE_BUILD_EXAMPLES OFF CACHE BOOL "" FORCE)
FetchContent_Declare(xcplite
  GIT_REPOSITORY https://github.com/vectorgrp/XCPlite.git
  GIT_TAG        v2.0.1)
FetchContent_MakeAvailable(xcplite)

# アドレス拡張(ADDR_EXT)の割り当てを「絶対アドレス = 0」にそろえる。
# a2ltool が作る A2L は ADDR_EXT 0（既定値）なので、XCPlite 側をこれに合わせる。
target_compile_definitions(xcplite PUBLIC OPTION_CAL_SEGMENTS_ABS)
