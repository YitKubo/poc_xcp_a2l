# DBC -> C (pack/unpack) をビルド時に生成する。手書きのビット操作を避けるため。
find_program(CANTOOLS cantools REQUIRED)
set(DBC_FILE ${CMAKE_SOURCE_DIR}/interfaces/vecu_plant.dbc)
set(DBC_GEN_DIR ${CMAKE_BINARY_DIR}/generated)
add_custom_command(
  OUTPUT ${DBC_GEN_DIR}/vecu_plant.c ${DBC_GEN_DIR}/vecu_plant.h
  COMMAND ${CMAKE_COMMAND} -E make_directory ${DBC_GEN_DIR}
  COMMAND ${CANTOOLS} generate_c_source --database-name vecu_plant -o ${DBC_GEN_DIR} ${DBC_FILE}
  DEPENDS ${DBC_FILE}
  COMMENT "cantools: DBC -> C")
add_library(dbc_codec STATIC ${DBC_GEN_DIR}/vecu_plant.c)
target_include_directories(dbc_codec PUBLIC ${DBC_GEN_DIR})
