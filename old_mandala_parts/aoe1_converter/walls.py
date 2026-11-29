import glob
import os
from collections import namedtuple

import numpy as np
from PIL import Image

from aoe1_converter.anchor_processor import get_slx_data, get_anchoros_from_image_chunks, save_anchor_org, save_anchor
from aoe1_converter.cropping_tools_expanded import pad_side
from aoe1_converter.expand_image import plotter
from aoe1_converter.walls_processing import get_object_indexes, get_converter_points, Point, shift_indexes, \
    apply_mask, get_shadow_indexes, get_line_indexes

DEBUG_MATPLOTLIB_WALLS = True


def expand_images_and_slx_wall(input_slx_file, input_image_dir,
                               output_slx_file, output_image_dir, reference):
    slx_data = get_slx_data(input_slx_file)
    files_org = [filename for filename in glob.glob(input_image_dir + '/*.bmp') if filename[-5] != "d"]
    files_masks = [filename for filename in glob.glob(input_image_dir + '/*.bmp') if filename[-5] == "d"]
    if reference:
        ref_files_org = [filename for filename in glob.glob(reference + '/*.bmp') if filename[-5] != "d"]
        ref_files_masks = [filename for filename in glob.glob(reference + '/*.bmp') if filename[-5] == "d"]
    else:
        ref_files_org = None
        ref_files_masks = None

    anchor_coordineses = get_anchoros_from_image_chunks(slx_data)

    calc_data = get_processing_orders_wall(files_org, anchor_coordineses)
    # save_anchor(slx_data, calc_data, output_slx_file)

    process_image_wall_list_indexes(files_org, files_masks, output_image_dir, calc_data, ref_files_org, ref_files_masks)


def process_image_wall_list_indexes(file_paths, file_paths_masks, output_dir, calc_data, ref_files_org, ref_files_masks,
                                    debug_matplotlib=DEBUG_MATPLOTLIB_WALLS):
    idx = 0
    #for filename, filename_mask, trans_data,ref, ref_mask in zip(file_paths, file_paths_masks, calc_data, ref_files_org, ref_files_masks):
    for i in range(len(file_paths)):
        coords_x_shift=-4
        coords_y_shift=0
        for j in range(len(calc_data[i]['corner_coords'])):
            calc_data[i]['corner_coords'][j] = Point(calc_data[i]['corner_coords'][j][0] + coords_x_shift,
                                                  calc_data[i]['corner_coords'][j][1] + coords_y_shift)

        # if idx == 3 or idx == 4:
        #     indexes = get_object_indexes(trans_data['corner_coords'], data_mask, move_y_down=move_y_down,
        #                                  is_trapeze=False)
        # else:
        filename= file_paths[i]
        filename_mask= file_paths_masks[i]
        trans_data= calc_data[i]
        if ref_files_org:
            ref= ref_files_org[i]
            ref_mask= ref_files_masks[i]

        im_loaded = Image.open(filename_mask)
        data_mask = np.asarray(im_loaded)
        im_loaded = Image.open(filename)
        data_image = np.asarray(im_loaded)

        if ref_files_org:
            im_loaded = Image.open(ref)
            data_image_ref = np.asarray(im_loaded)
            data_image_ref = pad_side(data_image_ref, (data_image.shape[0]- data_image_ref.shape[0], 0),x_padding=False)

            im_loaded = Image.open(ref_mask)
            data_mask_ref = np.asarray(im_loaded)
            data_mask_ref = pad_side(data_mask_ref, (data_mask.shape[0] - data_mask_ref.shape[0], 0), x_padding=False)


        data_image_backup = np.copy(data_image)
        data_mask_backup =  np.copy(data_mask)

        if ref_files_org:
            shadow_indexes = get_shadow_indexes(data_mask, shadow_size=40)
        else:
            shadow_indexes = get_shadow_indexes(data_mask, shadow_size=80)
        # data_mask_shadow = np.copy(data_mask)
        # data_mask_shadow[shadow_indexes] = 0, 0, 0
        # plotter(data_mask_shadow) if debug_matplotlib else None
        if ref_files_org:
            shift_number = 3
        else:
            shift_number= 46
        arz = [
            (40,10), (20,5),  (30,5)
        ]
        for i in range(0,shift_number):
            move_up_bottom=arz[i][0]
            shift_down=arz[i][1]

            # move_up_bottom=40
            # shift_down=39

            #if i == 20:
            indexes = get_object_indexes(trans_data['corner_coords'], data_mask, move_up_bottom=move_up_bottom)
            #line_indexes = get_line_indexes(data_mask)
            data_mask_tmp_copy = np.copy(data_mask)
            data_mask[indexes] = 0, 0, 0
            plotter(data_mask) if debug_matplotlib else None

            shift_indexes(data_image, indexes, shift_down=shift_down, merge_shadow=False)
            shift_indexes(data_mask, indexes, shift_down=shift_down, merge_shadow=False)

            shift_indexes(data_mask, shadow_indexes, shift_down=shift_down, merge_shadow=False)
            shift_indexes(data_image, shadow_indexes, shift_down=shift_down, merge_shadow=True, mask_array=data_mask)

            # data_mask[indexes] = 0, 0, 0
            # data_mask[shadow_indexes] = 0, 0, 0
            #plotter(data_mask) if debug_matplotlib else None
            #plotter(data_image) if debug_matplotlib else None


        #apply_mask(data_image, data_mask)

        # im3 = Image.fromarray(data, mode="RGB")
        # result_file = os.path.join(output_dir, os.path.basename(filename))
        # im3.save(result_file)
        if ref_files_org:
            plotter(np.concatenate([data_image,data_image_ref], axis=1)) if debug_matplotlib else None
            plotter(np.concatenate([data_mask,data_mask_ref], axis=1)) if debug_matplotlib else None

        else:
            plotter(np.concatenate([data_mask,data_mask_backup], axis=1)) if debug_matplotlib else None
            plotter(np.concatenate([data_image,data_image_backup], axis=1)) if debug_matplotlib else None
        idx += 1


def get_processing_orders_wall(files_path_list, anchor_coordineses):
    calc_data_list = list()
    for idx, filename in enumerate(files_path_list):  # assuming gif
        if idx == 3:
            print("asd")
        im_loaded = Image.open(filename)
        data = np.asarray(im_loaded)
        calc_data_list.append(get_calc_data_wall(data, anchor_coordineses[idx]))
    return calc_data_list


def get_calc_data_wall(img, anch):
    x, y = img.shape[1], img.shape[0]
    anch_x, anch_y = anch[0], anch[1]
    corner_coords = get_converter_points(anch)

    pad_x = get_diffs(corner_coords[0].x, corner_coords[2].x, x)
    anch_x += pad_x[0]
    new_corner_coords_x = update_axis(corner_coords, pad_x[0])

    pad_y = get_diffs(corner_coords[1].y, corner_coords[3].y, y)
    anch_y += pad_y[0]
    new_corner_coords_y = update_axis(new_corner_coords_x, pad_y[0], axis=1)

    return {
        "resolution_org": img.shape,
        "resolution_pad_x": pad_x,
        "resolution_pad_y": pad_y,
        "scaled_new_anchor": (anch_x, anch_y),
        "old_anchor": (anch[0], anch[1]),
        "corner_coords": new_corner_coords_y

    }


def update_axis(corner_coords, value, axis=0):
    new_corner_coords = list()
    for point in corner_coords:
        new_point = [point[0], point[1]]
        new_point[axis] += value
        new_corner_coords.append(Point(new_point[0], new_point[1]))
    return new_corner_coords


def get_diffs(left_top, right_bottom, img_size_axis):
    pad = [0, 0]
    if left_top < 0:
        pad[0] = -left_top

    if right_bottom + pad[0] > img_size_axis:
        pad[1] = right_bottom - img_size_axis

    return pad
