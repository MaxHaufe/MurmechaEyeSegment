//
// Created by max on 29/08/25.
//

#ifndef CONFIG_HPP
#define CONFIG_HPP
#include <nlohmann/json.hpp>
#include <fstream>
#include <iostream>
#include <opencv2/core/types.hpp>

using namespace cv;


struct ConfigData {
    // camera setup params, not subject to optimization
    Point center;
    uint16_t radius_outer;
    uint16_t radius_inner;
    std::pair<Point, Point> pole0left;
    std::pair<Point, Point> pole0right;
    std::pair<Point, Point> pole1left;
    std::pair<Point, Point> pole1right;
    std::pair<Point, Point> pole2left;
    std::pair<Point, Point> pole2right;


    // thresholds and pipeline parameters
    // subject to optimization
    // color thresholding
    int lower_h;
    int lower_s;
    int lower_v;
    int upper_h;
    int upper_s;
    int upper_v;

    // Gaussian Blur
    int kSizeGaussian; // 5
    float sigma; // 1.5

    //Morph
    int kSizeClose; // 3

    // Filter by area
    // below the threshold, labeled areas are discarded, in pxls
    int filterThresh; //20,

    // Connect Poles (pxl)
    // find ends in a distance of max thresh pixels near poles
    int poleDistThresh; // 50

    // Pruning thresholds (pxl)
    //min for pruning at the mirror edge,
    //max for closest to camera
    int pruningMinThick; // 6
    int pruningMaxThick; // 22

    // Trail Decomposition
    // last n and next an pixels to consider at an intersection for dir calc.
    size_t bufSize; // 75
};

class Config {
private:
    static Config *instance;
    ConfigData data;
    Config() { load(); }

    void load() {
        std::ifstream f(CONFIG_PATH);
        if (f.is_open()) {
            nlohmann::ordered_json j = nlohmann::ordered_json::parse(f);
            std::cout << "Loaded JSON: " << j.dump(4) << std::endl;

            data.center.x = j["center"]["x"];
            data.center.y = j["center"]["y"];
            data.radius_outer = j["radius_outer"];
            data.radius_inner = j["radius_inner"];

            // pole coordinates
            data.pole0left.first.x = j["pole0left"][0]["x"];
            data.pole0left.first.y = j["pole0left"][0]["y"];
            data.pole0left.second.x = j["pole0left"][1]["x"];
            data.pole0left.second.y = j["pole0left"][1]["y"];

            data.pole0right.first.x = j["pole0right"][0]["x"];
            data.pole0right.first.y = j["pole0right"][0]["y"];
            data.pole0right.second.x = j["pole0right"][1]["x"];
            data.pole0right.second.y = j["pole0right"][1]["y"];

            data.pole1left.first.x = j["pole1left"][0]["x"];
            data.pole1left.first.y = j["pole1left"][0]["y"];
            data.pole1left.second.x = j["pole1left"][1]["x"];
            data.pole1left.second.y = j["pole1left"][1]["y"];

            data.pole1right.first.x = j["pole1right"][0]["x"];
            data.pole1right.first.y = j["pole1right"][0]["y"];
            data.pole1right.second.x = j["pole1right"][1]["x"];
            data.pole1right.second.y = j["pole1right"][1]["y"];

            data.pole2left.first.x = j["pole2left"][0]["x"];
            data.pole2left.first.y = j["pole2left"][0]["y"];
            data.pole2left.second.x = j["pole2left"][1]["x"];
            data.pole2left.second.y = j["pole2left"][1]["y"];

            data.pole2right.first.x = j["pole2right"][0]["x"];
            data.pole2right.first.y = j["pole2right"][0]["y"];
            data.pole2right.second.x = j["pole2right"][1]["x"];
            data.pole2right.second.y = j["pole2right"][1]["y"];

            // HSV thresholds
            data.lower_h = j["lower_h"];
            data.lower_s = j["lower_s"];
            data.lower_v = j["lower_v"];

            data.upper_h = j["upper_h"];
            data.upper_s = j["upper_s"];
            data.upper_v = j["upper_v"];

            // gaussian blur
            data.kSizeGaussian = j["kSizeGaussian"];
            data.sigma = j["sigma"];

            // morph parameters
            data.kSizeClose = j["kSizeClose"];

            // filter by area
            data.filterThresh = j["filterThresh"];

            // connect Poles
            data.poleDistThresh = j["poleDistThresh"];

            // pruning thresholds
            data.pruningMinThick = j["pruningMinThick"];
            data.pruningMaxThick = j["pruningMaxThick"];

            // bufSize for dir calc
            data.bufSize = j["bufSize"];
        } else {
            throw std::runtime_error("Cant open config");
        }
    }

public:
    static Config &get() {
        if (!instance) instance = new Config();
        return *instance;
    }

    // for Hyperparameter optimization
    static void setParams(int lh, int ls, int lv, int uh, int us, int uv,
                          int kSizeGaussian, float sigma, int kSizeClose,
                          int filterThresh, int poleDistThresh,
                          int pruningMinThick, int pruningMaxThick, int bufSize) {
        if (!instance) instance = new Config();

        // HSV thresholds
        instance->data.lower_h = lh;
        instance->data.lower_s = ls;
        instance->data.lower_v = lv;
        instance->data.upper_h = uh;
        instance->data.upper_s = us;
        instance->data.upper_v = uv;

        // Pipeline parameters
        instance->data.kSizeGaussian = kSizeGaussian;
        instance->data.sigma = sigma;
        instance->data.kSizeClose = kSizeClose;
        instance->data.filterThresh = filterThresh;
        instance->data.poleDistThresh = poleDistThresh;
        instance->data.pruningMinThick = pruningMinThick;
        instance->data.pruningMaxThick = pruningMaxThick;
        instance->data.bufSize = bufSize;
    }

    // for cam setup - center, radius,  pole coords
    // this only used for hyperparam optimization as well
    // I have two different experiments with different camera params.
    static void setCameraParams(Point center, uint16_t radius_outer, uint16_t radius_inner,
                                std::pair<Point, Point> pole0left, std::pair<Point, Point> pole0right,
                                std::pair<Point, Point> pole1left, std::pair<Point, Point> pole1right,
                                std::pair<Point, Point> pole2left, std::pair<Point, Point> pole2right) {
        if (!instance) instance = new Config();
        std::cout << "New Camera params with center " << center.x << ", " << center.y  << std::endl;
        instance->data.center = center;
        instance->data.radius_outer = radius_outer;
        instance->data.radius_inner = radius_inner;
        instance->data.pole0left = pole0left;
        instance->data.pole0right = pole0right;
        instance->data.pole1left = pole1left;
        instance->data.pole1right = pole1right;
        instance->data.pole2left = pole2left;
        instance->data.pole2right = pole2right;
    }

    static void reload() {
        if (instance) instance->load();
    }

    const ConfigData &params() const { return data; }
};


#define CFG Config::get().params()
#define RELOAD_CONFIG Config::reload()

#endif //CONFIG_HPP
