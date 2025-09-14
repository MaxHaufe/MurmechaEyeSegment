#!/bin/bash

# image names
img_names3=(
    "3_2trailcross_fresh"
    "3_2trailcross_pole"
    "3_2trailcross_pole_old"
    "3_cross_complex"
    "3_longexp1"
    "3_longexp2"
    "3_longexp3"
    "3_longexp4"
    "3_longexp5"
    "3_nothing"
    "3_perfect_scenario"
    "3_perfect_scenario_older"
    "3_trail"
    "3_trail_reflect"
    "3_trail_reflect2"
)

img_names2=(
    "2_better_pole"
    "2_complex"
    "2_complex2"
    "2_cross_complex"
    "2_fresh"
    "2_line"
    "2_own"
)


resolutions=(
    "96"
    ""
    "320"
    "296"
    "240"
    "178"
    "144"
    "128"
)

# first no CV, then 3, then 2
all_targets=("" "${img_names3[@]}" "${img_names2[@]}")

job_count=0

# foreach resolution
for res in "${resolutions[@]}"; do
    # out dir name
    if [ -z "$res" ]; then
        res_dir="no_res"
        res_param=""
    else
        res_dir="${res}x${res}"
        res_param="$res"
    fi

    out_path="de_results/400iter_10_sept/${res_dir}" # TODO: change here for path

    # foreach target
    for target in "${all_targets[@]}"; do
        if [ -z "$target" ]; then
            job_name="opt_no_targ_${res_dir}"
        else
            job_name="opt_${target}_${res_dir}"
        fi

        # fire
        sbatch --job-name="$job_name" run_single.sh "$target" "$out_path" "$res_param"
        ((job_count++))
    done
done

echo "Submitted $job_count jobs with ${#resolutions[@]} resolutions and ${#all_targets[@]} targets each"