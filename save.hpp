//
// Created by max on 25/08/25.
//

#ifndef SAVE_HPP
#define SAVE_HPP
#include <unordered_set>
#include <fstream>
#include <sstream>
#include <string>

#include <opencv2/opencv.hpp>

/*this is not used*/

using namespace cv;

inline void save(const std::vector<std::vector<Point> > &pointSets,
                 const std::string &filename) {
    std::ofstream csvFile(filename, std::ios::app);

    int instance = 0;
    for (const auto &pointSet: pointSets) {
        for (const auto &point: pointSet) {
            csvFile << instance << "," << point.x << "," << point.y << "\n";
        }
        instance++;
    }

    csvFile.close();
}


#endif //SAVE_HPP
