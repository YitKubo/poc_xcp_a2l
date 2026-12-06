add_executable(vecu
  src/main.c
  src/app/ctrl.c
  src/io/can_io.c
  src/xcp/xcp_if.c)
target_include_directories(vecu PRIVATE src)
target_compile_options(vecu PRIVATE -Wall -Wextra)
target_link_libraries(vecu PRIVATE xcplite dbc_codec SilKit::SilKit)

# 計測対象とパラメータ。名前を並べるだけで、アドレスと型は ELF から取る
add_a2l_generation(vecu ${CMAKE_CURRENT_SOURCE_DIR}/a2l/template.a2l ${CMAKE_BINARY_DIR}/vecu.a2l
  MEASUREMENTS g_speed_meas g_speed_target g_duty
               g_ctrl_state.integrator g_ctrl_state.error g_ctrl_state.task_counter
  CHARACTERISTICS g_kp g_ki)
