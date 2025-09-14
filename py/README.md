# short overview

## how to build

```./build.sh```

always rebuild after changing cpp files
compiler optimizations are on, sometimes weird stuff happens, I am almost certain it's not because of them

requires pybind and opencv

## files

run all files in parent directory;
```cd ..```
->
python py/hausdorff.py

- hausdorff.py
  - core functionality
  - handles image loading and downscaling, gt loading and downscaling
  - distance measure and visualization (yes the code is bad)
  - allows config setting 
  - pretty much the gate to the C++ code
- de_optimizer.py
  - single DE instance, can be used to run in parallel by starting multiple with different params
  - used for running on cluster
- results.py
  - lets see if this goes public TODO: