cmake_minimum_required(VERSION 3.18 FATAL_ERROR)
project(Embedder LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

set(Torch_DIR "${CMAKE_SOURCE_DIR}/libtorch/share/cmake/Torch")
find_package(Torch REQUIRED)

set(PYBIND11_FINDPYTHON ON)
set(Python_EXECUTABLE "/venv/bin/python")

find_package(pybind11 REQUIRED)

pybind11_add_module(embedder_cpp main.cpp)

find_library(TORCH_PYTHON_LIBRARY torch_python PATH "${TORCH_INSTALL_PREFIX}/lib")
target_link_libraries(embedder_cpp PRIVATE ${TORCH_LIBRARIES} ${TORCH_PYTHON_LIBRARY})

target_compile_definitions(embedder_cpp PRIVATE TORCH_API_INCLUDE_EXTENSION_H)