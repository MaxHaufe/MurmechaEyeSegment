#!/bin/bash
module purge
module load CMake/3.24.3-GCCcore-11.3.0
module load Python/3.10.4-GCCcore-11.3.0
module load pybind11/2.9.2-GCCcore-11.3.0
module load OpenCV/4.6.0-foss-2022a-CUDA-11.7.0-contrib
module load tbb/2021.5.0-GCCcore-11.3.0

export PYTHONPATH="$HOME/.local/lib/python3.10/site-packages:$PYTHONPATH"


# pip install --user --force-reinstall numpy scipy matplotlib pillow pandas  # this was key

#export PATH="$HOME/.local/bin:$PATH"   # AI added this ?!?!