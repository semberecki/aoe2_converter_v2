import math

import numpy as np

from aoe1_converter.globals import SCALE, res_step_no_residue_period


def round_proper(x):
    if x - math.floor(x) < 0.5:
        return math.floor(x)
    else:
        return math.ceil(x)


def init_dim(dim_x):
    return math.ceil(dim_x / res_step_no_residue_period) * res_step_no_residue_period


def precalculate_anch(res, dim, anch):
    new_arch_org = get_anchor_value_from_resolution_axis(dim, res, anch)
    new_anch, anch_diff = get_modifier_anchor_and_diff(new_arch_org)
    return new_anch, anch_diff


def process_resolution(arch, dim, res):
    new_anch, anch_diff = precalculate_anch(res, dim, arch)
    res_diff = math.floor((res - dim) / 2)
    return anch_diff, new_anch, res_diff


def check_resolution(res, dim, arch):
    anch_diff, new_anch, res_diff = process_resolution(arch, dim, res)
    while abs(anch_diff) > res_diff:
        res += res_step_no_residue_period
        anch_diff, new_anch, res_diff = process_resolution(arch, dim, res)
    return res, new_anch, anch_diff


def  get_calc_data(img, anch, res_x=200, res_y=250, fixed_resolution=False):
    if not fixed_resolution:
        res_x = init_dim(img.shape[1])
        res_y = init_dim(img.shape[0])
        res_x, anch_x, anch_diff_x = check_resolution(res_x, img.shape[1], anch[0])
        res_y, anch_y, anch_diff_y = check_resolution(res_y, img.shape[0], anch[1])
        approx_sizes = [res_x, res_y]
    else:
        anch_x, anch_diff_x = precalculate_anch(res_x, img.shape[1], anch[0])
        anch_y, anch_diff_y = precalculate_anch(res_y, img.shape[0], anch[1])
        approx_sizes = [res_x, res_y]

    scaled_new_anchor_drift_fix_x, scaled_new_anchor_drift_fix_y = get_anchor_drift_removed(anch_diff_x, anch_diff_y,
                                                                                            anch_x, anch_y)
    scaled_left_pad, scaled_top_pad = anchor_padding_cropping(img, approx_sizes)

    scaled_new_anchor_x = scaled_new_anchor_drift_fix_x - scaled_left_pad
    scaled_new_anchor_y = scaled_new_anchor_drift_fix_y - scaled_top_pad
    resolution_scaled = round_proper(approx_sizes[1] * SCALE), round_proper(approx_sizes[0] * SCALE)

    return {
        "resolution_org": img.shape,
        "resolution_padded": (approx_sizes[1], approx_sizes[0]),
        "resolution_scaled": resolution_scaled,
        "anchor_org": (anch[0], anch[1]),
        "new_anchor": (anch_x, anch_y),
        "scaled_new_anchor": (scaled_new_anchor_x, scaled_new_anchor_y),
        "diffs": (anch_diff_x, anch_diff_y)

    }


def get_anchor_drift_removed(anch_diff_x, anch_diff_y, anch_x, anch_y):
    scaled_new_anchor = int(SCALE * anch_x), int(SCALE * anch_y)
    scaled_new_anchor_drift_fix_x = scaled_new_anchor[0] - int(anch_diff_x * SCALE)
    scaled_new_anchor_drift_fix_y = scaled_new_anchor[1] - int(anch_diff_y * SCALE)
    return scaled_new_anchor_drift_fix_x, scaled_new_anchor_drift_fix_y


def anchor_padding_cropping(img, approx_sizes):
    scaled_diff_x = SCALE * (approx_sizes[0] - img.shape[1])
    scaled_diff_y = SCALE * (approx_sizes[1] - img.shape[0])
    scaled_left_pad = int(np.floor((scaled_diff_x) / 2).astype(np.uint16))
    scaled_top_pad = int(np.floor((scaled_diff_y) / 2).astype(np.uint16))
    return scaled_left_pad, scaled_top_pad


def get_anchor_value_from_resolution(img, approx_sizes, anch):
    diff_x = approx_sizes[0] - img.shape[1]
    diff_y = approx_sizes[1] - img.shape[0]
    left_pad = np.floor((diff_x) / 2).astype(np.uint16)
    top_pad = np.floor((diff_y) / 2).astype(np.uint16)
    new_arch_x_org = anch[0] + int(left_pad)
    new_arch_y_org = anch[1] + int(top_pad)
    return new_arch_x_org, new_arch_y_org


def get_anchor_value_from_resolution_axis(img_shape, approx_size, anch_dim):
    diff = approx_size - img_shape
    pad = np.floor((diff) / 2).astype(np.uint16)
    new_arch_org = anch_dim + int(pad)
    return new_arch_org


def get_modifier_anchor_and_diff(corrected_value):
    diff = corrected_value % res_step_no_residue_period

    if diff >= res_step_no_residue_period // 2:
        final_modifier_anchor = corrected_value + (res_step_no_residue_period - diff)
        diff = (res_step_no_residue_period - diff)
    else:
        final_modifier_anchor = corrected_value - diff
        diff = -diff
    return final_modifier_anchor, diff
