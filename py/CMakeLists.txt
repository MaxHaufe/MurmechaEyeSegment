cmake_minimum_required(VERSION 3.10) # 3.30 is fine too, but let's keep it compatible
project(image_processor)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

set(CMAKE_BUILD_TYPE Release CACHE STRING "Build type")

find_package(OpenCV REQUIRED)
# find_package(pybind11 REQUIRED)
find_package(Python3 COMPONENTS Interpreter Development REQUIRED)
find_package(pybind11 REQUIRED)

#add_executable(Segment_openCV_pc main.cpp
#        zhangsuen.hpp
#        zhangsuen.cpp
#        image_processing.cpp
#        image_processing.hpp
#        #        SkeletonGraph.cpp
#        #        SkeletonGraph.hpp
#        Graph.cpp
#        Graph.hpp
#
#        CurveDir.hpp
#
#        RingBuffer.hpp
#        hungarian.cpp
#        hungarian.hpp
#        save.hpp)
set(SOURCES
        ../zhangsuen.hpp
        ../zhangsuen.cpp
        ../image_processing.cpp
        ../image_processing.hpp
        #        SkeletonGraph.cpp
        #        SkeletonGraph.hpp
        ../Graph.cpp
        ../Graph.hpp
        ../config.cpp
        ../config.hpp

        ../StaircaseRemover.hpp

        ../CurveDir.hpp

        ../RingBuffer.hpp
        ../hungarian.cpp
        ../hungarian.hpp
)


pybind11_add_module(image_processor
        ../wrapper.cpp
        ${SOURCES}
)

# json lib
include(FetchContent)

FetchContent_Declare(json
        GIT_REPOSITORY https://github.com/nlohmann/json.git
        GIT_TAG v3.11.3)

FetchContent_MakeAvailable(json)

# I had to add tbb here because of some weird error: /usr/bin/ld: CMakeFiles/Segment_openCV_pc.dir/SkeletonGraph.cpp.o: undefined reference to symbol '_ZN3tbb6detail2r114execution_slotEPKNS0_2d114execution_dataE'
target_link_libraries(image_processor PRIVATE ${OpenCV_LIBS} tbb nlohmann_json::nlohmann_json)
#target_link_libraries(Segment_openCV_pc PRIVATE ${OpenCV_LIBS} )

target_include_directories(image_processor PRIVATE ${OpenCV_INCLUDE_DIRS})

# Maximum runtime performance
target_compile_options(image_processor PRIVATE
        -O3 -march=native -mtune=native -ffast-math -DNDEBUG
        -funroll-loops -fomit-frame-pointer
)

target_compile_features(image_processor PRIVATE cxx_std_20)


set_target_properties(image_processor PROPERTIES
        CXX_VISIBILITY_PRESET "hidden"
        VISIBILITY_INLINES_HIDDEN TRUE
        INTERPROCEDURAL_OPTIMIZATION TRUE
)

#target_compile_definitions(image_processor PRIVATE CONFIG_PATH="./config.json")
target_compile_definitions(image_processor PRIVATE
        CONFIG_PATH="./config.json"
        NDEBUG
)
