cmake_minimum_required(VERSION 3.24)
project(sweet_gpu_tests LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

set(SWEET_TEST_BACKEND CPU CACHE STRING "CPU or CUDA")
set_property(CACHE SWEET_TEST_BACKEND PROPERTY STRINGS CPU CUDA)
set(SWEET_SOURCE_DIR "${CMAKE_CURRENT_LIST_DIR}/../.." CACHE PATH "SWEET checkout root")
set(SWEET_DEPS_DIR "$ENV{SWEET_DEPS_DIR}" CACHE PATH "SHTns/FFTW install prefix")
option(SWEET_TEST_SANITIZERS "Enable address and undefined behavior sanitizers" OFF)
if(NOT SWEET_TEST_BACKEND MATCHES "^(CPU|CUDA)$")
    message(FATAL_ERROR "SWEET_TEST_BACKEND must be CPU or CUDA")
endif()
if(NOT EXISTS "${SWEET_SOURCE_DIR}/src/include/sweet/Data/Sphere2D/DataSpectral.cpp")
    message(FATAL_ERROR "Set SWEET_SOURCE_DIR to a SWEET checkout")
endif()
if(NOT IS_DIRECTORY "${SWEET_DEPS_DIR}/include" OR NOT IS_DIRECTORY "${SWEET_DEPS_DIR}/lib")
    message(FATAL_ERROR "Set SWEET_DEPS_DIR to the SHTns/FFTW installation prefix")
endif()

find_package(GTest CONFIG QUIET)
if(NOT GTest_FOUND)
    include(FetchContent)
    set(INSTALL_GTEST OFF CACHE BOOL "" FORCE)
    set(BUILD_GMOCK OFF CACHE BOOL "" FORCE)
    set(gtest_force_shared_crt ON CACHE BOOL "" FORCE)
    FetchContent_Declare(googletest
        URL https://github.com/google/googletest/archive/03597a01ee50ed33e9dfd640b249b4be3799d395.zip
        TIMEOUT 60)
    FetchContent_MakeAvailable(googletest)
endif()

find_path(SHTNS_INCLUDE_DIR shtns.h PATHS "${SWEET_DEPS_DIR}/include" NO_DEFAULT_PATH REQUIRED)
find_path(FFTW_INCLUDE_DIR fftw3.h PATHS "${SWEET_DEPS_DIR}/include" NO_DEFAULT_PATH REQUIRED)
find_library(FFTW_LIBRARY NAMES fftw3 PATHS "${SWEET_DEPS_DIR}/lib" NO_DEFAULT_PATH REQUIRED)
find_package(Threads REQUIRED)
set(sphere_root "${SWEET_SOURCE_DIR}/src/include/sweet/Data")
add_library(sweet_test_backend STATIC
    "${sphere_root}/Sphere2D/DataGrid.cpp"
    "${sphere_root}/Sphere2D/DataSpectral.cpp"
    "${sphere_root}/Sphere2D/Operators.cpp"
    "${sphere_root}/Sphere2DComplex/DataGrid.cpp"
    "${sphere_root}/Sphere2DComplex/DataSpectral.cpp"
    "${sphere_root}/Sphere2DComplex/Operators.cpp")
target_include_directories(sweet_test_backend SYSTEM PUBLIC
    "${SWEET_SOURCE_DIR}/src/include" "${SHTNS_INCLUDE_DIR}" "${FFTW_INCLUDE_DIR}")
target_compile_definitions(sweet_test_backend PUBLIC
    SWEET_THREADING_SPACE=0 SWEET_THREADING_TIME_REXI=0 SWEET_MPI=0
    SWEET_USE_SPHERE2D_SPECTRAL_SPACE=1 SWEET_USE_LIBFFT=1)
if(SWEET_TEST_BACKEND STREQUAL "CUDA")
    find_package(CUDAToolkit REQUIRED)
    find_path(SHTNS_CUDA_INCLUDE_DIR shtns_cuda.h PATHS "${SWEET_DEPS_DIR}/include" NO_DEFAULT_PATH REQUIRED)
    find_library(SHTNS_LIBRARY NAMES shtns_cuda PATHS "${SWEET_DEPS_DIR}/lib" NO_DEFAULT_PATH REQUIRED)
    target_include_directories(sweet_test_backend SYSTEM PUBLIC "${SHTNS_CUDA_INCLUDE_DIR}")
    target_compile_definitions(sweet_test_backend PUBLIC SWEET_USE_SPHERE2D_GPU=1)
    target_link_libraries(sweet_test_backend PUBLIC
        "${SHTNS_LIBRARY}" "${FFTW_LIBRARY}" Threads::Threads ${CMAKE_DL_LIBS}
        CUDA::cufft CUDA::nvrtc CUDA::cudart CUDA::cuda_driver)
else()
    find_library(SHTNS_LIBRARY NAMES shtns PATHS "${SWEET_DEPS_DIR}/lib" NO_DEFAULT_PATH REQUIRED)
    target_compile_definitions(sweet_test_backend PUBLIC SWEET_USE_SPHERE2D_GPU=0)
    target_link_libraries(sweet_test_backend PUBLIC
        "${SHTNS_LIBRARY}" "${FFTW_LIBRARY}" Threads::Threads ${CMAKE_DL_LIBS})
endif()

add_executable(sphere2d_tests
    cpp/test_spectral.cpp cpp/test_operators.cpp
    cpp/test_backend.cpp cpp/test_lifecycle.cpp cpp/test_cuda_buffer.cpp
    cpp/test_merge_regressions.cpp)
target_include_directories(sphere2d_tests PRIVATE support)
target_link_libraries(sphere2d_tests PRIVATE GTest::gtest_main sweet_test_backend)
add_executable(sphere2d_existing_regression "${SWEET_SOURCE_DIR}/src/tests/core_sphere2d_backend.cpp")
target_link_libraries(sphere2d_existing_regression PRIVATE sweet_test_backend)

if(CMAKE_CXX_COMPILER_ID MATCHES "Clang|GNU")
    target_compile_options(sphere2d_tests PRIVATE -Wall -Wextra -Wpedantic)
endif()
add_subdirectory("${SWEET_SOURCE_DIR}/tests/cuda_buffer" cuda_buffer_contract)

if(SWEET_TEST_SANITIZERS)
    if(NOT CMAKE_CXX_COMPILER_ID MATCHES "Clang|GNU")
        message(FATAL_ERROR "SWEET_TEST_SANITIZERS requires Clang or GCC")
    endif()
    foreach(target sweet_test_backend sphere2d_tests sphere2d_existing_regression test_cuda_buffer)
        target_compile_options(${target} PRIVATE -fsanitize=address,undefined -fno-omit-frame-pointer)
        target_link_options(${target} PUBLIC -fsanitize=address,undefined)
    endforeach()
endif()

enable_testing()
include(GoogleTest)
gtest_discover_tests(sphere2d_tests DISCOVERY_MODE PRE_TEST
    PROPERTIES TIMEOUT 60 LABELS "sphere2d;${SWEET_TEST_BACKEND}")
add_test(NAME ExistingRegression.CoreSphere2DBackend COMMAND sphere2d_existing_regression)
set_tests_properties(ExistingRegression.CoreSphere2DBackend
    PROPERTIES TIMEOUT 60 LABELS "sphere2d;${SWEET_TEST_BACKEND}")
