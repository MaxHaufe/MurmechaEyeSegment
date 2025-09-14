import json
import sys
from datetime import datetime
from pathlib import Path
from scipy.optimize import differential_evolution, LinearConstraint
import numpy as np
import hashlib

import hausdorff

def generate_seed(cv_target, base_seed=20250904):
    if cv_target is None:
        cv_target = "none"

    # deterministic hash
    hash_input = f"{base_seed}_{cv_target}".encode('utf-8')
    hash_obj = hashlib.md5(hash_input)
    seed = int(hash_obj.hexdigest()[:8], 16)  # first 8 hex chars as int

    return seed

def run_de_optimization(cv_target=None,output_dir="de_results", res=None):
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    maxpoledist = None
    if res:
        maxpoledist = int(res/12)
    else:
        maxpoledist = int(480/12)

    bounds = [
        # HSV thresholds
        (0, 180),    # lower_h
        (0, 255),    # lower_s
        (0, 255),    # lower_v
        (0, 180),    # upper_h
        (0, 255),    # upper_s
        (0, 255),    # upper_v

        # Gaussian Blur
        (0, 7),     # kSizeGaussian TODO: must be odd
        (0.1, 7.0),  # sigma

        # Morph
        (0, 7),     # kSizeClose 0,7 is 1..15

        # Filter by area
        (1, 100),    # filterThresh

        # Connect Poles
        (1,maxpoledist),   # poleDistThresh -> maxpoledist so the pole zones dont overlap

        # Pruning thresholds
        (2, 30),     # pruningMinThick
        (2, 30),    # pruningMaxThick

        # Buffer size
        (25, 100)      # bufSize
    ]

    # Load data
    # TODO: put this somewhere else
    # gt_labels = load_ground_truth_from_csv("py/lbls/lbl.csv")
    # img_list2 = ["better_pole", "fresh", "two_trails2"]
    # imgs = []
    # load_imgs()


    # HSV constraints: lower_h < upper_h, lower_s < upper_s, lower_v < upper_v
    # pruningMinThick < pruningMaxThick
    A = np.zeros((4, 14))

    # lower_h < upper_h: lower_h - upper_h < 0
    A[0, 0] = 1   # lower_h
    A[0, 3] = -1  # upper_h

    # lower_s < upper_s: lower_s - upper_s < 0
    A[1, 1] = 1   # lower_s
    A[1, 4] = -1  # upper_s

    # lower_v < upper_v: lower_v - upper_v < 0
    A[2, 2] = 1   # lower_v
    A[2, 5] = -1  # upper_v

    # pruningMinThick < pruningMaxThick
    A[3, 11] = 1  # pruningMinThick
    A[3, 12] = -1 # pruningMaxThick

    constraints = LinearConstraint(A, -np.inf, -1e-6)  # Use small negative value instead of 0 for strict inequality

    # IMPORTANT:  This has to go before load_all
    if cv_target:
        if cv_target in hausdorff.img_names2:
            print("Removing " + cv_target + " from img2list")
            hausdorff.img_names2.remove(cv_target)
        elif cv_target in hausdorff.img_names3:
            print("Removing " + cv_target + " from img3list")
            hausdorff.img_names3.remove(cv_target)
        else:
            raise RuntimeError("Cant CV_target")

    hausdorff.load_all()

    if res:
        hausdorff.downsize(res)




    integrality_mask = [True] * 14
    integrality_mask[7] = False     # sigma is float

    seed = generate_seed(cv_target)
    print("Seed " + str(seed))


    result = differential_evolution(
        hausdorff.fitness_function,
        bounds,
        constraints=constraints,
        seed=seed,
        maxiter=400, # 2000
        # popsize=25,  # 40
        popsize=15,  # 40
        integrality=integrality_mask,
        workers=1,
        disp=True,
        polish=False # got stuck here??
    )

    # parameter names in order
    param_names = [
        "lower_h", "lower_s", "lower_v",
        "upper_h", "upper_s", "upper_v",
        "kSizeGaussian", "sigma", "kSizeClose",
        "filterThresh", "poleDistThresh",
        "pruningMinThick", "pruningMaxThick", "bufSize"
    ]

    # params based on integrality mask
    params_dict = {}
    for i, (name, val) in enumerate(zip(param_names, result.x)):
        if name in ["kSizeGaussian", "kSizeClose"]:
            # 'val' back to an odd kernel size
            #k = 2 * index + 1
            kernel_size = int(2 * val + 1)
            params_dict[name] = kernel_size

        elif integrality_mask[i]:
            params_dict[name] = int(val)
        else:
            params_dict[name] = float(val)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    if cv_target:
        base_filename = f"{cv_target}_{timestamp}"
    else:
        base_filename = f"no_cv_{timestamp}"

    # Save params
    config_filename = f"{output_dir}/{base_filename}_config.json"
    with open(config_filename, 'w') as f:
        json.dump(params_dict, f, indent=4)

    result_dict = {
        'cv': cv_target,
        'n_iter': result.nit,
        # 'instance': instance_id,
        'params': params_dict,
        'score': float(result.fun),
        'seed': seed,
        'timestamp': datetime.now().isoformat()
    }

    result_file = Path(output_dir) / f"{base_filename}_result_.json"
    with open(result_file, 'w') as f:
        json.dump(result_dict, f)

    print(f"Instance {base_filename} done. Score: {result.fun:.6f}")
if __name__ == "__main__":
    # instance_id = int(sys.argv[1])


    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('--targ', default=None, help='Target parameter')
    parser.add_argument('--out_path', default="de_results", help='Output path')
    parser.add_argument('--res', type=int, default=None, help='Resolution parameter')


    args = parser.parse_args()
    run_de_optimization(args.targ, args.out_path, args.res)