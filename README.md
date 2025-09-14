# short overview

## how to build

cmake

CMakelists contains two logic branches
- standalone (used for development)
- IDF component (used to compile for ESP32)

## run_single.sh and run_all.sh

- is used to run on cluster
- run_all.sh runs 23 (22 imgs + 1 no-CV) * 8 (resolutions) = 184 jobs
- for hyperparameter Optimization

### how to build and run (on cluster)

```bash
module purge
module load CMake/3.24.3-GCCcore-11.3.0
module load Python/3.10.4-GCCcore-11.3.0
module load pybind11/2.9.2-GCCcore-11.3.0  
module load OpenCV/4.6.0-foss-2022a-CUDA-11.7.0-contrib
module load tbb/2021.5.0-GCCcore-11.3.0

export PYTHONPATH="$HOME/.local/lib/python3.10/site-packages:$PYTHONPATH"

# this needs to happen only once
pip install --user --force-reinstall numpy scipy matplotlib pillow pandas

# build if you haven't
cd py
./build.sh

./run_all.sh # or single, or whatever

```

after re-login modules have to be loaded again

## cpp sources

- config.cpp/hpp 
  - deals with reading the parameters of the pipeline from file
  - allows setting parameters for hyperparameter optimization
- CurveDir.hpp
  - direction calculation for trail decomposition, detailed explanation in Masters Thesis
- Graph.cpp/hpp
  - Graph library for Trail pruning and decomposition
  - core of the image processing pipeline
  - transform skeletonized image into a graph representation
  - possible memory leak/issue 
    - cant find a segfault
    - issue happens for lower resolutions with specific parameter sets
    - the program is not deterministic anymore (even though it should be)
    - **ONLY happens when called from python**, c++ code behaves fine (deterministic)
    - an example of this can be found in branch **TODO**:
  - code quality is horrendous
- hungarian.cpp/hpp
  - not mine, Hungarian assignment matching
- image_processing.cpp/hpp
  - ROI masking, some graph functionality that should be in the Graph class
  - Opencv processing up until Pruning
- RingBuffer.hpp
  - circular buffer for trial direction calculation
- StaircaseRemover.hpp
  - Non-Graph based post-procesisng to remove staircase artifacts
- wrapper.cpp
  - wraps cpp for python
- zhangsuen
  - not mine, thinning algo implementation, algorithm in book by parker


## directiories
- de_results
  - results from DIfferential evolution runs
- pre_results
  - results from old DIfferential evolution runs
- imgs
  - testing images for development, testing and plot generation
- labeling
  - labeled images, labels, VIA project for Differential Evolution