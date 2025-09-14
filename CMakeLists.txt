cmake_minimum_required(VERSION 3.10)

#if (DEFINED ENV{IDF_PATH})
#if (CMAKE_PROJECT_NAME STREQUAL "idf")
if(DEFINED IDF_TARGET)
    # ESP-IDF component
    idf_component_register(
        SRCS
            zhangsuen.cpp
            image_processing.cpp
            config.cpp
            Graph.cpp
            hungarian.cpp
        INCLUDE_DIRS
            .
            ../../main/opencv

            REQUIRES
    )
#    # Be aware that the order of the librairies is important
#    add_prebuilt_library(opencv_imgcodecs "../../main/opencv/libopencv_imgcodecs.a")
#
#    # https://github.com/joachimBurket/esp32-opencv/issues/9
#    #add_prebuilt_library(libpng "opencv/3rdparty/liblibpng.a")
#    add_prebuilt_library(libpng "../../main/opencv/3rdparty/liblibpng.a" PRIV_REQUIRES esp_rom)
#
#    # https://github.com/espressif/esp-idf/issues/10496#issuecomment-1374208449
#    #add_prebuilt_library(libsetjmp_test ${LIB_FILE} PRIV_REQUIRES esp_rom)
#
#    add_prebuilt_library(libzlib "../../main/opencv/3rdparty/libzlib.a")
#    add_prebuilt_library(opencv_imgproc "../../main/opencv/libopencv_imgproc.a")
#    add_prebuilt_library(opencv_core "../../main/opencv/libopencv_core.a")
#    add_prebuilt_library(ade "../../main/opencv/libade.a")
#
#
#    set(IMGCODEC_DEP libpng libzlib)
#    target_link_libraries(opencv_imgcodecs INTERFACE ${IMGCODEC_DEP})
#
#    set(CORE_DEP libzlib)
#    target_link_libraries(opencv_core INTERFACE ${CORE_DEP})
#
#    set(OPENCV_DEP opencv_imgcodecs opencv_imgproc opencv_core)
##    target_link_libraries(${COMPONENT_LIB} ${OPENCV_DEP})

    # json lib
    include(FetchContent)

    FetchContent_Declare(json
            GIT_REPOSITORY https://github.com/nlohmann/json.git
            GIT_TAG v3.11.3)

    FetchContent_MakeAvailable(json)

    # I had to add tbb here because of some weird error: /usr/bin/ld: CMakeFiles/Segment_openCV_pc.dir/SkeletonGraph.cpp.o: undefined reference to symbol '_ZN3tbb6detail2r114execution_slotEPKNS0_2d114execution_dataE'
#    target_link_libraries(${COMPONENT_LIB} PRIVATE ${OPENCV_DEP} nlohmann_json::nlohmann_json)
    target_link_libraries(${COMPONENT_LIB} PRIVATE nlohmann_json::nlohmann_json)

    target_compile_definitions(${COMPONENT_LIB} PRIVATE CONFIG_PATH="/spiffs/config.json")


else ()
    project(Segment_openCV_pc)

    set(CMAKE_CXX_STANDARD 20)

    find_package(OpenCV REQUIRED)

    add_executable(Segment_openCV_pc main.cpp
            zhangsuen.hpp
            zhangsuen.cpp
            image_processing.cpp
            image_processing.hpp
            config.cpp
            config.hpp
            #        SkeletonGraph.cpp
            #        SkeletonGraph.hpp
            Graph.cpp
            Graph.hpp
            StaircaseRemover.hpp

            CurveDir.hpp

            RingBuffer.hpp
            hungarian.cpp
            hungarian.hpp
            save.hpp)

    # json lib
    include(FetchContent)

    FetchContent_Declare(json
            GIT_REPOSITORY https://github.com/nlohmann/json.git
            GIT_TAG v3.11.3)

    FetchContent_MakeAvailable(json)

    # I had to add tbb here because of some weird error: /usr/bin/ld: CMakeFiles/Segment_openCV_pc.dir/SkeletonGraph.cpp.o: undefined reference to symbol '_ZN3tbb6detail2r114execution_slotEPKNS0_2d114execution_dataE'
    target_link_libraries(Segment_openCV_pc PRIVATE ${OpenCV_LIBS} tbb nlohmann_json::nlohmann_json)
    #target_link_libraries(Segment_openCV_pc PRIVATE ${OpenCV_LIBS} )

    target_include_directories(Segment_openCV_pc PRIVATE ${OpenCV_INCLUDE_DIRS})
    target_compile_definitions(Segment_openCV_pc PRIVATE CONFIG_PATH="./config.json")
endif ()