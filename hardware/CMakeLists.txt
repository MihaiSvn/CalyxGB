cmake_minimum_required(VERSION 3.10)

#name of project and language
project(CalyxGBHardware C)

#where the .h files are
include_directories(include)

#executable and the source file from where it's compiled
add_executable(calyx_input_daemon src/calyx_input_daemon.c)

# adding lgpio library
target_link_libraries(calyx_input_daemon lgpio)