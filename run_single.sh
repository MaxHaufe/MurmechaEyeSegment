#!/bin/bash
#SBATCH --job-name=image_proc
#SBATCH --account=fakmai
#SBATCH --ntasks=1
#SBATCH --time=2-00:00:00
#SBATCH --output=logs/%x_%j.out
#SBATCH --error=logs/%x_%j.err
#SBATCH --partition=paul

#module purge
#module load CMake/3.24.3-GCCcore-11.3.0
#module load Python/3.10.4-GCCcore-11.3.0
#module load pybind11/2.9.2-GCCcore-11.3.0
#module load OpenCV/4.6.0-foss-2022a-CUDA-11.7.0-contrib
#module load tbb/2021.5.0-GCCcore-11.3.0
#
## Override system packages
#export PYTHONPATH="$HOME/.local/lib/python3.10/site-packages:$PYTHONPATH"
#export PATH="$HOME/.local/bin:$PATH"

# parse
TARG="$1"
OUT_PATH="$2"
RES="$3"

# build command
CMD="python py/de_optimizer.py"

if [ -n "$TARG" ]; then
    CMD="$CMD --targ $TARG"
fi

if [ -n "$OUT_PATH" ]; then
    CMD="$CMD --out_path $OUT_PATH"
fi

if [ -n "$RES" ]; then
    CMD="$CMD --res $RES"
fi

# run
eval $CMD