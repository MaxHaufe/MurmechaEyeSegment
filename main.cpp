// #include <opencv2/ximgproc.hpp>
#include <fstream>
#include <opencv2/imgcodecs.hpp>

#include "zhangsuen.hpp"
# include "image_processing.hpp"



void p(const std::string name) {
    // if intersectchaos, make left half of image black
    Mat img = imread(name, IMREAD_COLOR);

    // if intersectchaos, make left half of image black -> I should have gotten a simpler intersection image
    // Rect leftHalf(0, 0, img.cols / 2, img.rows);
    // img(leftHalf) = cv::Scalar(0, 0, 0);

    processImage(img);
}



int main() {
    // std::string image_path = "/home/max/Nextcloud/Uni/4.Semester/Segment_openCV_pc/imgs/exp1/captured_image_1748951977.png";
    // std::string image_path = "/home/max/Nextcloud/Uni/4.Semester/Segment_openCV_pc/imgs/exp1/two_trails.png";
    // std::string image_path = "/home/max/Nextcloud/Uni/4.Semester/Segment_openCV_pc/imgs/exp1/captured_image_1748952173.png";
    // std::string image_path = "/home/max/Nextcloud/Uni/4.Semester/Segment_openCV_pc/imgs/exp1/fresh2.png";

    // std::string image_path = "/home/max/Nextcloud/Uni/4.Semester/Segment_openCV_pc/imgs/exp2/captured_image_1755172983.png";
    // std::string image_path = "/home/max/Nextcloud/Uni/4.Semester/Segment_openCV_pc/imgs/exp2/light.png";
    // std::string image_path = "/home/max/Nextcloud/Uni/4.Semester/Segment_openCV_pc/imgs/exp2/fresh.png";
    // std::string image_path = "/home/max/Nextcloud/Uni/4.Semester/Segment_openCV_pc/imgs/exp2/intersectchaos.png";
    // std::string image_path = "/home/max/Nextcloud/Uni/4.Semester/Segment_openCV_pc/imgs/exp2/two_trails2.png";
    // std::string image_path = "/home/max/Nextcloud/Uni/4.Semester/Segment_openCV_pc/imgs/exp2/two_trails.png";
    // std::string image_path = "/home/max/Nextcloud/Uni/4.Semester/Segment_openCV_pc/imgs/exp2/better_pole.png";
    // std::string image_dir = "/home/max/Nextcloud/Uni/4.Semester/Segment_openCV_pc/imgs/exp2/";
    // std::string image_dir_prev = "/home/max/Nextcloud/Uni/4.Semester/Segment_openCV_pc/imgs/exp1/";
    // std::string name = "better_pole";

    // std::string image_path = "/home/max/Nextcloud/Uni/4.Semester/Segment_openCV_pc/imgs/exp3/nix.png";
    // std::string image_path = "/home/max/Nextcloud/Uni/4.Semester/Segment_openCV_pc/imgs/exp3/1trail.png";
    // std::string image_path = "/home/max/Nextcloud/Uni/4.Semester/Segment_openCV_pc/imgs/exp3/cross.png";
    // std::string image_path = "/home/max/Nextcloud/Uni/4.Semester/Segment_openCV_pc/imgs/exp3/complex.png";
    // std::string image_path = "/home/max/Nextcloud/Uni/4.Semester/Segment_openCV_pc/imgs/exp3/scenario.png";
    // std::string image_path = "/home/max/Nextcloud/Uni/4.Semester/Segment_openCV_pc/imgs/exp3/scenario2.png";

    // std::string image_path = "/home/max/Nextcloud/Uni/4.Semester/Segment_openCV_pc/labeling/2_line.png";
    // std::string image_path = "/home/max/Nextcloud/Uni/4.Semester/Segment_openCV_pc/labeling/2_fresh.png";
    std::string image_path = "/home/max/Nextcloud/Uni/4.Semester/Segment_openCV_pc/labeling/3_perfect_scenario.png";

    // std::string image_path = "/home/max/Nextcloud/Uni/4.Semester/Segment_openCV_pc/py/out_imgs/scaled/128/2_fresh.png"; // segfault candidate
    // std::string image_path = "/home/max/Nextcloud/Uni/4.Semester/Segment_openCV_pc/py/out_imgs/scaled/96/2_cross_complex.png"; // segfault candidate


    p(image_path);

    // std::vector<std::string> img_list = {
    //     "better_pole",
    //     "fresh",
    //     "two_trails2"
    // };
    //
    //
    // // bench(image_path);
    // for (const auto &name: img_list) {
    //     std::string image_path = image_dir + name;
    //     Mat img = imread(image_path + ".png", IMREAD_COLOR);
    //
    //     // Rect leftHalf(0, 0, img.cols / 2, img.rows);
    //     // img(leftHalf) = cv::Scalar(0, 0, 0);
    //
    //     const auto &trails = processImage(img);
    //     save(trails, name + ".csv");
    // }
    return 0;
}
