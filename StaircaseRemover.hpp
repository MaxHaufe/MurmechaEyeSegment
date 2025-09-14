//
// Created by max on 31/08/25.
//

#ifndef STAIRCASEREMOVER_HPP
#define STAIRCASEREMOVER_HPP

#include <opencv2/opencv.hpp>
#include <vector>

using namespace cv;

class StaircaseRemover {
    inline static const std::vector<Point> offsets8 = {
        {-1, -1}, {-1, 0}, {-1, 1},
        {0, -1}, {0, 1},
        {1, -1}, {1, 0}, {1, 1}
    };

    // 3x3 patterns for staircase corner removal
    // 0 = must be background, 1 = must be foreground, -1 = dont care
    const std::vector<std::vector<std::vector<int> > > staircasePatterns = {
        // top-left corner
        {
            {0, 0, -1},
            {0, 1, 1},
            {-1, 1, -1}
        },

        //  top-right corner
        {
            {-1, 0, 0},
            {1, 1, 0},
            {-1, 1, -1}
        },

        // bottom-left corner
        {
            {-1, 1, -1},
            {0, 1, 1},
            {0, 0, -1}
        },

        // bottom-right corner
        {
            {-1, 1, -1},
            {1, 1, 0},
            {-1, 0, 0}
        }
    };

public:
    void removeStaircasePixels(Mat &skeleton) {
        bool changed = true;
        while (changed) {
            changed = false;
            Mat toRemove = Mat::zeros(skeleton.size(), CV_8UC1);

            for (int y = 1; y < skeleton.rows - 1; y++) {
                for (int x = 1; x < skeleton.cols - 1; x++) {
                    if (skeleton.at<uchar>(y, x) == 0) continue;

                    if (shouldRemovePixel(skeleton, x, y)) {
                        toRemove.at<uchar>(y, x) = 255;
                        changed = true;
                        std::cout << "Rm px " << x << "," << y << std::endl;
                    }
                }
            }

            // Remove marked pixels
            for (int y = 0; y < skeleton.rows; y++) {
                for (int x = 0; x < skeleton.cols; x++) {
                    if (toRemove.at<uchar>(y, x) == 255) {
                        skeleton.at<uchar>(y, x) = 0;
                    }
                }
            }
        }

    }

private:
    bool shouldRemovePixel(const Mat &image, int x, int y) {
        for (const auto &pattern: staircasePatterns) {
            bool matches = true;

            // Check 3x3 neighborhood
            for (int dy = -1; dy <= 1; dy++) {
                for (int dx = -1; dx <= 1; dx++) {
                    int nx = x + dx;
                    int ny = y + dy;
                    int patternValue = pattern[dy + 1][dx + 1];

                    if (patternValue == -1) continue; // Don't care

                    bool hasPixel = false;
                    if (nx >= 0 && nx < image.cols && ny >= 0 && ny < image.rows) {
                        hasPixel = (image.at<uchar>(ny, nx) != 0);
                    }

                    if ((patternValue == 1 && !hasPixel) || (patternValue == 0 && hasPixel)) {
                        matches = false;
                        break;
                    }
                }
                if (!matches) break;
            }

            if (matches) return true;
        }
        return false;
    }

    static int getOppositeIndex(int idx) {
        // Map each index to its opposite in the 8-neighborhood
        const std::vector<int> opposites = {7, 6, 5, 4, 3, 2, 1, 0};
        return opposites[idx];
    }

    static bool hasNeighbor(const Mat &image, int x, int y, int offset_idx) {
        const Point &offset = offsets8[offset_idx];
        int nx = x + offset.x;
        int ny = y + offset.y;

        if (nx < 0 || nx >= image.cols || ny < 0 || ny >= image.rows) {
            return false;
        }

        return image.at<uchar>(ny, nx) != 0;
    }
};


#endif //STAIRCASEREMOVER_HPP
