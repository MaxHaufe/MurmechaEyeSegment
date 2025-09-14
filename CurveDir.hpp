//
// Created by max on 22/08/25.
//

#ifndef CURVEDIR_HPP
#define CURVEDIR_HPP

#include <vector>
#include <cmath>
#include <numeric>
#include <stdexcept>

#include <opencv2/opencv.hpp>
using namespace cv;


class CurveDirectionCalculator {
public:
    static double calculateDirectionAngleSegmentMean(const std::vector<Point> &points) {
        const size_t n = points.size();
        if (n < 2) throw std::invalid_argument("Need at least 2 points");

        double sum_x = 0.0, sum_y = 0.0;
        for (size_t i = 1; i < n; ++i) {
            const double dx = points[i].x - points[i - 1].x;
            const double dy = points[i].y - points[i - 1].y;
            const double L = std::hypot(dx, dy); // weight by length
            if (L == 0.0) continue;
            const double a = std::atan2(dy, dx); // angle diff
            sum_x += L * std::cos(a);
            sum_y += L * std::sin(a);
        }
        if (std::hypot(sum_x, sum_y) < 1e-15) {
            // degenerate case
            return atan2(points.back().y - points.front().y,
                         points.back().x - points.front().x);
        }
        return std::atan2(sum_y, sum_x);
    }

    // normalize to +- pi
    static double angleDifference(double a, double b) {
        double diff = std::atan2(std::sin(a - b), std::cos(a - b));
        return diff;
    }
};


#endif //CURVEDIR_HPP
