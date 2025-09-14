#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include <pybind11/numpy.h>
#include <opencv2/opencv.hpp>
#include "config.hpp"
#include "image_processing.hpp"


namespace py = pybind11;

// Convert numpy array to cv::Mat
cv::Mat numpy_to_mat(py::array_t<uint8_t> input) {
    py::buffer_info buf_info = input.request();

    if (buf_info.ndim != 3) {
        throw std::runtime_error("bad dim");
    }

    cv::Mat mat(buf_info.shape[0], buf_info.shape[1], CV_8UC3, (unsigned char*)buf_info.ptr);
    return mat.clone();
}

// TODO: onvert cv::Point to tuple for Python -> done
std::vector<std::vector<std::tuple<int, int>>> processImageWrapper(py::array_t<uint8_t> img_array) {
    cv::Mat img = numpy_to_mat(img_array);

    // base function
    const auto& trails = processImage(img);

    //    return type cv::point -> tuple
    std::vector<std::vector<std::tuple<int, int>>> result;
    for (const auto& trail : trails) {
        std::vector<std::tuple<int, int>> trail_tuples;
        for (const auto& point : trail) {
            trail_tuples.emplace_back(point.x, point.y);
        }
        result.push_back(trail_tuples);
    }

    return result;
}

PYBIND11_MODULE(image_processor, m) {
    m.doc() = "Image processing module with trail detection";

    // main processing locic
    m.def("process_image", &processImageWrapper, "Process image and return trails as list of point tuples",
          py::arg("image"));
//    m.def("reload_config", [](){ Config::reload(); });
    //sets imgproc params
    m.def("set_params", [](int lh, int ls, int lv, int uh, int us, int uv,
                           int kSizeGaussian, float sigma, int kSizeClose,
                           int filterThresh, int poleDistThresh,
                           int pruningMinThick, int pruningMaxThick, int bufSize) {
        Config::setParams(lh, ls, lv, uh, us, uv, kSizeGaussian, sigma, kSizeClose,
                         filterThresh, poleDistThresh, pruningMinThick, pruningMaxThick, bufSize);
    });
    //sets camera params
    m.def("set_camera_params", [](py::tuple center, int radius_outer, int radius_inner,
                                  py::tuple pole0left_p1, py::tuple pole0left_p2,
                                  py::tuple pole0right_p1, py::tuple pole0right_p2,
                                  py::tuple pole1left_p1, py::tuple pole1left_p2,
                                  py::tuple pole1right_p1, py::tuple pole1right_p2,
                                  py::tuple pole2left_p1, py::tuple pole2left_p2,
                                  py::tuple pole2right_p1, py::tuple pole2right_p2) {
        Point centerPt(center[0].cast<int>(), center[1].cast<int>());

        std::pair<Point, Point> pole0left(
            Point(pole0left_p1[0].cast<int>(), pole0left_p1[1].cast<int>()),
            Point(pole0left_p2[0].cast<int>(), pole0left_p2[1].cast<int>())
        );
        std::pair<Point, Point> pole0right(
            Point(pole0right_p1[0].cast<int>(), pole0right_p1[1].cast<int>()),
            Point(pole0right_p2[0].cast<int>(), pole0right_p2[1].cast<int>())
        );
        std::pair<Point, Point> pole1left(
            Point(pole1left_p1[0].cast<int>(), pole1left_p1[1].cast<int>()),
            Point(pole1left_p2[0].cast<int>(), pole1left_p2[1].cast<int>())
        );
        std::pair<Point, Point> pole1right(
            Point(pole1right_p1[0].cast<int>(), pole1right_p1[1].cast<int>()),
            Point(pole1right_p2[0].cast<int>(), pole1right_p2[1].cast<int>())
        );
        std::pair<Point, Point> pole2left(
            Point(pole2left_p1[0].cast<int>(), pole2left_p1[1].cast<int>()),
            Point(pole2left_p2[0].cast<int>(), pole2left_p2[1].cast<int>())
        );
        std::pair<Point, Point> pole2right(
            Point(pole2right_p1[0].cast<int>(), pole2right_p1[1].cast<int>()),
            Point(pole2right_p2[0].cast<int>(), pole2right_p2[1].cast<int>())
        );

        Config::setCameraParams(centerPt, radius_outer, radius_inner,
                               pole0left, pole0right, pole1left, pole1right,
                               pole2left, pole2right);
    });
}