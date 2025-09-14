import contextlib
from contextlib import redirect_stdout, redirect_stderr
from PIL import Image

# import cv2
import numpy as np
from matplotlib.colors import ListedColormap
from scipy.spatial.distance import directed_hausdorff
from scipy.optimize import linear_sum_assignment, differential_evolution
import matplotlib.pyplot as plt
import json
import pandas as pd
from multiprocessing import Process, Queue
import signal

import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), 'build'))
import image_processor

PENALTY = 480 # image size


def interpolate_polyline(points, spacing=2):
    """
    annotations are coarse polyline points, interpolate between them, otherwise hausdorff distance suffers
    """
    if len(points) < 2:
        return points

    points = np.array(points)

    # Calculate cumulative distances
    distances = np.sqrt(np.sum(np.diff(points, axis=0) ** 2, axis=1))
    cumulative_distances = np.concatenate(([0], np.cumsum(distances)))
    total_distance = cumulative_distances[-1]

    # Sample every `spacing` pixels along the curve
    num_points = max(len(points), int(total_distance / spacing))
    sample_distances = np.linspace(0, total_distance, num_points)

    # Interpolate x and y coordinates
    interp_x = np.interp(sample_distances, cumulative_distances, points[:, 0])
    interp_y = np.interp(sample_distances, cumulative_distances, points[:, 1])

    return list(zip(interp_x.astype(int), interp_y.astype(int)))


def parse_ground_truth_labels(label_string):
    """ground truth label format: [trail_id, x1, y1, x2, y2, ...]"""
    values = list(map(float, label_string.split(',')))
    trail_id = int(values[0])
    coords = values[1:]
    points = [(int(coords[i]), int(coords[i + 1])) for i in range(0, len(coords), 2)]
    return trail_id, points


def hausdorff_distance_with_points(set1, set2):
    """
    technically we could use the checkerboard distance.... TODO:

    :param set1:
    :param set2:
    :return:
    """
    set1 = np.array(set1)
    set2 = np.array(set2)

    # Use scipy's directed Hausdorff
    dist_1_to_2, idx_1, idx_2_closest = directed_hausdorff(set1, set2)
    dist_2_to_1, idx_2, idx_1_closest = directed_hausdorff(set2, set1)

    hausdorff_dist = max(dist_1_to_2, dist_2_to_1)

    # Get extreme points
    max_point1 = tuple(set1[idx_1]) if dist_1_to_2 >= dist_2_to_1 else tuple(set1[idx_1_closest])
    max_point2 = tuple(set2[idx_2]) if dist_2_to_1 >= dist_1_to_2 else tuple(set2[idx_2_closest])

    return hausdorff_dist, max_point1, max_point2


def solve_assignment_problem(pred_trails, gt_dict, max_distance=1000):
    pred_indices = list(pred_trails.keys())
    gt_indices = list(gt_dict.keys())

    n_pred = len(pred_indices)
    n_gt = len(gt_indices)

    # cost matrix
    max_dim = max(n_pred, n_gt)
    cost_matrix = np.full((max_dim, max_dim), max_distance)

    #  actual Hausdorff distances
    for i, pred_idx in enumerate(pred_indices):
        for j, gt_idx in enumerate(gt_indices):
            pred_trail = pred_trails[pred_idx]
            gt_trail = gt_dict[gt_idx]

            if len(pred_trail) > 0 and len(gt_trail) > 0:
                hausdorff_dist, _, _ = hausdorff_distance_with_points(pred_trail, gt_trail)
                cost_matrix[i, j] = hausdorff_dist

    #  scipy Hungarian algorithm
    row_ind, col_ind = linear_sum_assignment(cost_matrix)

    matches = []
    unmatched_pred = set(pred_indices)
    unmatched_gt = set(gt_indices)

    for row, col in zip(row_ind, col_ind):
        if row < n_pred and col < n_gt:
            pred_idx = pred_indices[row]
            gt_idx = gt_indices[col]
            distance = cost_matrix[row, col]

            if distance < max_distance:
                matches.append((pred_idx, gt_idx, distance))
                unmatched_pred.discard(pred_idx)
                unmatched_gt.discard(gt_idx)

    return matches, list(unmatched_pred), list(unmatched_gt)



def visualize_matching_results(img, pred_trails, gt_dict, matches, name):
    fig, ax = plt.subplots(figsize=(12, 10))

    # ax.imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    ax.imshow(img[:,:,::-1]) # BGR->RGB
    # ax.set_title(name)

    n_gt = len(gt_dict)
    n_pred = len(pred_trails)

    # red GT

    blue_shades= plt.cm.cool(np.linspace(0.3, 0.9, n_gt))
    # blue  predicted
    # red_shades= plt.cm.spring(np.linspace(0, 0.4, n_pred))
    # red_shades= plt.cm.Wistia(np.linspace(0, 1, n_pred))
    # red_shades= plt.cm.cool(np.linspace(0.3, 1, n_pred))
    # red_shades= plt.cm.seismic(np.linspace(0.2, 1, n_pred))
    all_colors = plt.cm.tab10(range(10))
    non_green_colors = [all_colors[i] for i in [0, 1, 4, 5, 6, 7, 8, 9]]
    # colors = non_green_colors[:n_pred]
    custom_colors = ['#FF0000', '#DC143C', '#FF1493', '#8B008B', '#0080FF']
    custom_cmap = ListedColormap(custom_colors)
    colors = custom_cmap(np.linspace(0, 1, n_pred))
    red_shades = {idx: colors[i % 10] for i, idx in enumerate(pred_trails.keys())}


    # Create mapping from indices to colors
    pred_colors= {idx: red_shades[i] for i, idx in enumerate(pred_trails.keys())}

    # plot predicted trails
    for pred_idx, pred_trail in pred_trails.items():
        if len(pred_trail) > 0:
            pred_x, pred_y = zip(*pred_trail)
            ax.scatter(pred_x, pred_y, c=[pred_colors[pred_idx]], s=30, alpha=0.7,
                       label=f'Pred {pred_idx}')
    ax.set_xlim(0, img.shape[1])
    ax.set_ylim(img.shape[0], 0)
    ax.set_xticks([])
    ax.set_yticks([])

    plt.tight_layout()
    return fig


def load_ground_truth_from_csv(csv_path):
    """
    parses the VIA csv

    :param csv_path:
    :return:
    """
    # Read file to find header
    with open(csv_path, 'r') as f:
        lines = f.readlines()

    columns = ['metadata_id', 'file_list', 'flags', 'temporal_coordinates', 'spatial_coordinates', 'metadata']
    for line in lines:
        if line.startswith('# CSV_HEADER ='):
            columns = line.split('=', 1)[1].strip().split(',')
            break

    df = pd.read_csv(csv_path, comment='#', names=columns)
    gt_labels = {}

    for _, row in df.iterrows():
        file_list = json.loads(row['file_list'])
        image_name = file_list[0]

        if image_name not in gt_labels:
            gt_labels[image_name] = []

        coords = json.loads(row['spatial_coordinates'])
        if coords[0] == 6:  # POLYLINE shape
            coord_values = coords[1:]
            trail_idx = len(gt_labels[image_name])
            coords_str = f"{trail_idx}," + ",".join(map(str, coord_values))
            gt_labels[image_name].append(coords_str)

    return gt_labels


# TODO: refactor, take out vis
def analyze_image_trails_hungarian(img, predicted_trails, image_name, vis=True):
    if image_name not in gt_trails:
        print(f"No ground truth for {image_name}")
        return None


    gt_trails_img = gt_trails[image_name]
    gt_dict = {i:trail for i,trail in enumerate(gt_trails_img)}

    pred_trails = {i: trail for i, trail in enumerate(predicted_trails)}

    # hungarian
    matches, unmatched_pred, unmatched_gt = solve_assignment_problem(pred_trails, gt_dict)


    # TODO: for error measure make this give +600 for every mismatch of trails or something like this.
    print(f"\n=== Hungarian Algorithm Results for {image_name} ===")
    print(f"Number of predicted trails: {len(pred_trails)}")
    print(f"Number of ground truth trails: {len(gt_dict)}")
    # print(f"\nOptimal Matches:")

    total_distance = 0
    for pred_idx, gt_idx, distance in matches:
        # print(f"  Predicted {pred_idx} → Ground Truth {gt_idx}: {distance:.2f}px")
        total_distance += distance

    avg_distance = None
    dist = None
    if matches:
        avg_distance = total_distance / len(matches)
        dist = (total_distance + PENALTY * (len(unmatched_gt) + len(unmatched_pred))) / len(gt_dict)
        # print(f"\nAverage Hausdorff distance: {avg_distance:.2f}px")
        print(f"\nScore: {dist:.2f}")
    else:
        dist = PENALTY
        print(f"\nScore: {dist:.2f}")

    # if unmatched_pred:
    #     print(f"\nUnmatched predicted trails: {unmatched_pred}")
    #
    # if unmatched_gt:
    #     print(f"Unmatched ground truth trails: {unmatched_gt}")

    # Visualize results
    if vis:
        fig = visualize_matching_results(img, pred_trails, gt_dict, matches, image_name)
        # fig.savefig(f"py/out_imgs/segmented_overlay/{image_name}_{dist}.pdf", bbox_inches='tight')

        plt.show()

    return {
        'matches': matches,
        'unmatched_pred': unmatched_pred,
        'unmatched_gt': unmatched_gt,
        'avg_distance': avg_distance,
        'dist': dist
    }


def worker(queue, image_processor, cop):
    try:
        with suppress_cpp_output():
            result = image_processor.process_image(cop)
            queue.put(result)
    except:
        queue.put(None)


# if anything throws an exception or segfaults, we penalize it
def safe_process_image(image_processor, cop, timeout=3):
    queue = Queue()
    process = Process(target=worker, args=(queue, image_processor, cop))
    process.start()
    process.join(timeout)

    if process.is_alive():
        process.terminate()
        process.join()
        return None

    if process.exitcode != 0:  # segfault or other
        return None

    try:
        return queue.get_nowait()
    except:
        return None


def do(name_list, imgs_list, center_x, radius_outer, vis=False):
    dist = 0
    for name, img in zip(name_list, imgs_list):
        print("Processing: " + name)
        cop = img.copy()

        # try:
        #     predicted_trails = image_processor.process_image(cop)
        # except Exception:
        #     return float('inf')
        timeout = 3
        if vis:
            timeout = None  # no timeout for viz

        predicted_trails = safe_process_image(image_processor, cop, timeout)
        if predicted_trails is None:
            return float('inf')

        # center_x = 321
        # radius_outer = 239
        cutoff_left_x = center_x - radius_outer
        adjusted_coords = [[(x + cutoff_left_x, y) for x, y in trail] for trail in predicted_trails]

        results = analyze_image_trails_hungarian(img, adjusted_coords, name + ".png", vis)
        if name ==  "3_nothing":

            dist += len(predicted_trails) * PENALTY
            print("dist for nothing: " + str(len(predicted_trails) * PENALTY))
        else:
            dist += results['dist']
    return dist

def load_all():
    global imgs2, imgs3
    load_imgs(img_names2, imgs2)
    load_imgs(img_names3, imgs3)
    global gt_labels
    gt_labels = load_ground_truth_from_csv(label_dir + "labels.csv")
    # parse and interpolate ground truth
    for img_name in img_names2 + img_names3:
        if img_name == "3_nothing":
            continue
        name = img_name+".png"
        gt_trails[name] = []
        for label_string in gt_labels[name]:
            trail_id, points = parse_ground_truth_labels(label_string)
            gt_trails[name].append(interpolate_polyline(points))

def load_imgs(img_names, imgs):
    for name in img_names:
        image_path = label_dir + f"{name}.png"
        # img = cv2.imread(image_path, cv2.IMREAD_COLOR)
        img = np.array(Image.open(image_path).convert('RGB'))[:,:,::-1]  # RGB to BGR
        imgs.append(img)


@contextlib.contextmanager
def suppress_cpp_output():
    old_stdout = os.dup(1)
    old_stderr = os.dup(2)
    devnull = os.open(os.devnull, os.O_WRONLY)
    os.dup2(devnull, 1)
    os.dup2(devnull, 2)
    try:
        yield
    finally:
        os.dup2(old_stdout, 1)
        os.dup2(old_stderr, 2)
        os.close(devnull)
        os.close(old_stdout)
        os.close(old_stderr)


def set_camera_params_from_dict(cam_params):
    image_processor.set_camera_params(
        (cam_params["center"]["x"], cam_params["center"]["y"]),
        cam_params["radius_outer"], cam_params["radius_inner"],
        (cam_params["pole0left"][0]["x"], cam_params["pole0left"][0]["y"]),
        (cam_params["pole0left"][1]["x"], cam_params["pole0left"][1]["y"]),
        (cam_params["pole0right"][0]["x"], cam_params["pole0right"][0]["y"]),
        (cam_params["pole0right"][1]["x"], cam_params["pole0right"][1]["y"]),
        (cam_params["pole1left"][0]["x"], cam_params["pole1left"][0]["y"]),
        (cam_params["pole1left"][1]["x"], cam_params["pole1left"][1]["y"]),
        (cam_params["pole1right"][0]["x"], cam_params["pole1right"][0]["y"]),
        (cam_params["pole1right"][1]["x"], cam_params["pole1right"][1]["y"]),
        (cam_params["pole2left"][0]["x"], cam_params["pole2left"][0]["y"]),
        (cam_params["pole2left"][1]["x"], cam_params["pole2left"][1]["y"]),
        (cam_params["pole2right"][0]["x"], cam_params["pole2right"][0]["y"]),
        (cam_params["pole2right"][1]["x"], cam_params["pole2right"][1]["y"])
    )


def fitness_function(params):
    # b = "2_better_pole" in img_names2
    # print("BP in img2nm: " + str(b))
    # print("len imgs2: " + str(len(imgs2)))
    if any(np.isnan(params)):
        return 1e12

    (lower_h, lower_s, lower_v, upper_h, upper_s, upper_v,
     kSizeGaussian, sigma, kSizeClose, filterThresh, poleDistThresh,
     pruningMinThick, pruningMaxThick, bufSize) = params

    # lower_h, lower_s, lower_v, upper_h, upper_s, upper_v = params

    # HSV validation
    # if (lower_h >= upper_h or
    #         lower_s >= upper_s or
    #         lower_v >= upper_v):
    #     return float('inf')

    # if int(kSizeGaussian) % 2 == 0 or int(kSizeClose) % 2 == 0:
    #     return 1e12

    kSizeGaussian = 2*kSizeGaussian + 1
    kSizeClose = 2*kSizeClose+1

    # if pruningMinThick > pruningMaxThick:
    #     return float('inf')

    # image_processor.set_params(int(lower_h), int(lower_s), int(lower_v),
    #                            int(upper_h), int(upper_s), int(upper_v))

    image_processor.set_params(int(lower_h), int(lower_s), int(lower_v),
                               int(upper_h), int(upper_s), int(upper_v),
                               int(kSizeGaussian), sigma, int(kSizeClose),
                               int(filterThresh), int(poleDistThresh),
                               int(pruningMinThick), int(pruningMaxThick), int(bufSize))

    retval = 0
    with suppress_cpp_output():
        set_camera_params_from_dict(exp2_cam_params)
        retval += do(img_names2, imgs2, exp2_cam_params["center"]["x"], exp2_cam_params["radius_outer"])

        if retval == float('inf'):
            return 1e12

        set_camera_params_from_dict(exp3_cam_params)
        retval += do(img_names3, imgs3, exp3_cam_params["center"]["x"], exp3_cam_params["radius_outer"])

        if retval == float('inf'):
            return 1e12
    return retval


label_dir = "labeling/"
gt_labels = None
gt_trails = {}
# img_names2 = [
#     "better_pole",
#     "fresh",
#     "two_trails2"]
img_names2 = [
    "2_better_pole",
    "2_complex",
    "2_complex2",
    # "2_complex2_pole",
    "2_cross_complex",
    "2_fresh",
    "2_line",
    "2_own"
]
imgs2 = []
img_names3 = [
    "3_2trailcross_fresh",
    "3_2trailcross_pole",
    "3_2trailcross_pole_old",
    "3_cross_complex",
    "3_longexp1",
    "3_longexp2",
    "3_longexp3",
    "3_longexp4",
    "3_longexp5",
    "3_nothing",
    "3_perfect_scenario",
    "3_perfect_scenario_older",
    "3_trail",
    "3_trail_reflect",
    "3_trail_reflect2"
]
imgs3 = []

exp2_cam_params = {
    "center": {
        "x": 321,
        "y": 253
    },
    "radius_outer": 239,
    "radius_inner": 75,
    "pole0left": [
        {"x": 314, "y": 179},
        {"x": 303, "y": 13}
    ],
    "pole0right": [
        {"x": 335, "y": 179},
        {"x": 363, "y": 15}
    ],
    "pole1left": [
        {"x": 390, "y": 289},
        {"x": 538, "y": 355}
    ],
    "pole1right": [
        {"x": 380, "y": 300},
        {"x": 506, "y": 406}
    ],
    "pole2left": [
        {"x": 254, "y": 294},
        {"x": 124, "y": 387}
    ],
    "pole2right": [
        {"x": 249, "y": 280},
        {"x": 97, "y": 333}
    ]
}

exp3_cam_params = {
    "center": {
        "x": 323,
        "y": 241
    },
    "radius_outer": 240,
    "radius_inner": 73,
    "pole0left": [
        {"x": 317, "y": 167},
        {"x": 297, "y": 2}
    ],
    "pole0right": [
        {"x": 334, "y": 167},
        {"x": 356, "y": 3}
    ],
    "pole1left": [
        {"x": 390, "y": 272},
        {"x": 539, "y": 341}
    ],
    "pole1right": [
        {"x": 381, "y": 287},
        {"x": 506, "y": 392}
    ],
    "pole2left": [
        {"x": 263, "y": 283},
        {"x": 124, "y": 383}
    ],
    "pole2right": [
        {"x": 255, "y": 269},
        {"x": 96, "y": 330}
    ]
}

# def set_conf():
#     # 3_cross_complex
#     # image_processor.set_params(
#     #     53,    # lower_h
#     #     17,    # lower_s
#     #     39,    # lower_v
#     #     85,    # upper_h
#     #     222,   # upper_s
#     #     255,   # upper_v
#     #     3,     # kSizeGaussian
#     #     5.536288131352804,  # sigma
#     #     13,    # kSizeClose
#     #     40,    # filterThresh
#     #     11,    # poleDistThresh
#     #     14,    # pruningMinThick
#     #     22,    # pruningMaxThick
#     #     85     # bufSize
#     # )
#
#     # 3_2trailcross_pole
#     image_processor.set_params(
#         53,    # lower_h
#         16,    # lower_s
#         39,    # lower_v
#         85,    # upper_h
#         225,   # upper_s
#         255,   # upper_v
#         3,     # kSizeGaussian
#         6.257115536977242,  # sigma
#         13,    # kSizeClose
#         24,    # filterThresh
#         54,    # poleDistThresh
#         13,    # pruningMinThick
#         25,    # pruningMaxThick
#         83     # bufSize
#     )

def downsize(height, save=False):
    global PENALTY
    # penalty needs to decrease to current image size for comparability
    PENALTY = height
    width = int(640 * (height / 480))
    scale = height / 480

    # Scale camera parameters
    for params in [exp2_cam_params, exp3_cam_params]:
        params["center"]["x"] = int(params["center"]["x"] * scale)
        params["center"]["y"] = int(params["center"]["y"] * scale)
        params["radius_outer"] = int(params["radius_outer"] * scale)
        params["radius_inner"] = int(params["radius_inner"] * scale)

        for pole_key in ["pole0left", "pole0right", "pole1left", "pole1right", "pole2left", "pole2right"]:
            for point in params[pole_key]:
                point["x"] = int(point["x"] * scale)
                point["y"] = int(point["y"] * scale)

    # scale gt, yes this is inefficient, no I dont care
    for trails in gt_trails.values():
        for j, trail in enumerate(trails):
            scaled_trail = []
            for x, y in trail:
                point = (int(x * scale), int(y * scale))
                if point not in scaled_trail:
                    scaled_trail.append(point)
            trails[j] = scaled_trail

    # create output directory if saving
    if save:
        output_dir = f"py/out_imgs/scaled/{height}/"
        os.makedirs(output_dir, exist_ok=True)

    # Scale images
    for i, img in enumerate(imgs2):
        img_pil = Image.fromarray(img)
        img_resized = img_pil.resize((width, height), Image.Resampling.BOX)
        imgs2[i] = np.array(img_resized)

        if save:
            img_resized_array = np.array(img_resized)
            img_rgb = img_resized_array[:, :, ::-1]  # BGR -> RGB for saving
            img_rgb_pil = Image.fromarray(img_rgb)
            img_rgb_pil.save(f"{output_dir}{img_names2[i]}.png")

    for i, img in enumerate(imgs3):
        img_pil = Image.fromarray(img)
        img_resized = img_pil.resize((width, height), Image.Resampling.BOX)
        imgs3[i] = np.array(img_resized)

        if save:
            img_resized_array = np.array(img_resized)
            img_rgb = img_resized_array[:, :, ::-1]  # BGR -> RGB for saving
            img_rgb_pil = Image.fromarray(img_rgb)
            img_rgb_pil.save(f"{output_dir}{img_names3[i]}.png")
    # save scaled camera parameters
    if save:
        with open(f"{output_dir}exp2_cam_params.json", 'w') as f:
            json.dump(exp2_cam_params, f, indent=2)

        with open(f"{output_dir}exp3_cam_params.json", 'w') as f:
            json.dump(exp3_cam_params, f, indent=2)


# Example usage
if __name__ == "__main__":
    load_all()

    print("#############################################")

    downsize(128)

    set_camera_params_from_dict(exp2_cam_params)
    # set_conf()
    # with suppress_cpp_output():
    # b = do(img_names2, imgs2, exp2_cam_params["center"]["x"], exp2_cam_params["radius_outer"], vis=True)
    b = do(img_names2, imgs2, exp2_cam_params["center"]["x"], exp2_cam_params["radius_outer"])
    # print("test")
    set_camera_params_from_dict(exp3_cam_params)
    # with suppress_cpp_output():
    # a = do(img_names3, imgs3, exp3_cam_params["center"]["x"], exp3_cam_params["radius_outer"], vis=True)
    a = do(img_names3, imgs3, exp3_cam_params["center"]["x"], exp3_cam_params["radius_outer"])
    # print(do())

    print(a+b)