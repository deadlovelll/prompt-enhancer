cmake_minimum_required(VERSION 3.18 FATAL_ERROR)
project(Embedder LANGUAGES CXX)

# Используем C++17
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# LibTorch
set(Torch_DIR "${CMAKE_SOURCE_DIR}/libtorch/share/cmake/Torch")
find_package(Torch REQUIRED)

# Укажем CMake использовать наш Python из venv
set(PYBIND11_FINDPYTHON ON)
set(Python_EXECUTABLE "${CMAKE_CURRENT_SOURCE_DIR}/../../../../venv/bin/python")

find_package(pybind11 REQUIRED)

# Создаём наш биндинг
pybind11_add_module(embedder_cpp main.cpp)

# Линкуем LibTorch
target_link_libraries(embedder_cpp PRIVATE "${TORCH_LIBRARIES}")

# Опционально для расширений Torch
target_compile_definitions(embedder_cpp PRIVATE TORCH_API_INCLUDE_EXTENSION_H)