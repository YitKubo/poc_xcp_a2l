cmake_minimum_required(VERSION 3.22)
project(xcp_a2l_sils C)

set(CMAKE_C_STANDARD 11)
# PIE（位置独立実行ファイル）のままにする。
# XCPlite は「実行ファイルのロードアドレス + オフセット」で変数を指す。
# a2ltool が ELF から取るアドレスはこのオフセット（リンク時の仮想アドレス）なので、
# ASLR で実行ごとにロード先が変わっても A2L は有効なまま。
set(CMAKE_POSITION_INDEPENDENT_CODE ON)
add_compile_options(-g)

include(cmake/FetchXCPlite.cmake)    # XCP スレーブ (OSS)
find_package(SilKit REQUIRED CONFIG) # SIL Kit (OSS)
include(cmake/A2lGen.cmake)          # ビルド時に A2L を作る
include(cmake/DbcCodegen.cmake)      # DBC から C の pack/unpack を作る

add_subdirectory(vecu)
