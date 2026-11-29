import glob
import math
import os
from collections import namedtuple

import numpy as np
from PIL import Image, ImageDraw

from aoe1_converter.anchor_processor import get_slx_data, get_anchoros_from_image_chunks, save_anchor_org, save_anchor
from aoe1_converter.mandala_options import set_shadow, option4_where, runtime_avg, Diamond
from aoe1_converter.cropping_tools_expanded import pad_image_to_resolution, pad_side
from aoe1_converter.expand_image import plotter, expand_images_and_slx
from aoe1_converter.units import SLX_DEBUG, IMAGES_DEBUG

DEBUG_MATPLOTLIB_BUSHES= False

diamond7 = Diamond(7)
diamond5 = Diamond(5)
# def expand_images_and_slx_bush_scale(input_slx_file, input_image_dir,
#                                output_slx_file, output_image_dir):
#     SCALED_DIR = "bush_out_scaled/"
#     SCALED_DIR_SHADOW = "bush_outo_scaled_shadow/"
#     expand_images_and_slx(input_slx_file, SLX_DEBUG, SCALED_DIR + output_slx_file,
#                           input_image_dir, IMAGES_DEBUG, SCALED_DIR + output_image_dir)
#
#     expand_images_and_slx_bush(SCALED_DIR + output_slx_file, SCALED_DIR + output_image_dir,
#                                SCALED_DIR_SHADOW + output_slx_file, SCALED_DIR_SHADOW + output_image_dir)

def expand_images_and_slx_mandala(input_slx_file, input_image_dir,
                               output_slx_file, output_image_dir):
    slx_data = get_slx_data(input_slx_file)
    files_org = [filename for filename in glob.glob(input_image_dir + '/*.bmp') if filename[-5] != "d"]
    files_masks = [filename for filename in glob.glob(input_image_dir + '/*.bmp') if filename[-5] == "d"]
    anchor_coordineses = get_anchoros_from_image_chunks(slx_data)

    calc_data = get_processing_orders_bushes(files_org, anchor_coordineses)
    save_anchor(slx_data, calc_data, output_slx_file)

    # process_image_bushes(files_org, output_image_dir, calc_data)
    # process_image_bushes(files_masks, output_image_dir, calc_data, is_mask=True)
    indexes_list = process_image_bushes_list(files_org, output_image_dir, calc_data)
    process_image_bushes_list(files_masks, output_image_dir, calc_data, is_mask=True, input_indexes_list=indexes_list)


# def process_image_bushes(file_paths, output_dir, calc_data, is_mask = False,
#                          debug_matplotlib=DEBUG_MATPLOTLIB_BUSHES):
#
#     for filename, trans_data in zip(file_paths, calc_data):
#         im_loaded = Image.open(filename)
#         data = np.asarray(im_loaded)
#         #set_shadow(corner_coords, data)  # for testing
#         data = pad_side(data, trans_data['resolution_pad_x'])
#         data = pad_side(data, trans_data['resolution_pad_y'], x_padding=False)
#         option4_where(trans_data['corner_coords'], data, is_mask)
#
#         plotter(data) if debug_matplotlib else None
#
#         #plotter(data)  # left for debug
#         im3 = Image.fromarray(data, mode="RGB")
#         result_file = os.path.join(output_dir, os.path.basename(filename))
#         im3.save(result_file)


def process_image_bushes_list(file_paths, output_dir, calc_data, is_mask = False,
                            debug_matplotlib=DEBUG_MATPLOTLIB_BUSHES, input_indexes_list=None):
    #if indexes_list is None:
    indexes_list = list()
    idx =0
    index_image = None
    for filename, trans_data in zip(file_paths, calc_data):
        im_loaded = Image.open(filename)
        data = np.asarray(im_loaded)

        #trans_data['resolution_pad_x'][1] = trans_data['resolution_pad_x'][1]+20
        data = pad_side(data, trans_data['resolution_pad_x'])
        data = pad_side(data, trans_data['resolution_pad_y'], x_padding=False)

        #set_shadow(trans_data['corner_coords'], data)  # for testing
        # if input_indexes_list is not None:
        #     index_image = input_indexes_list[idx]

        # indexes = diamond7.option5_where(trans_data['corner_coords'], data, is_mask, index_image)
        # indexes_list.append(indexes)
        #
        # indexes = diamond5.option5_where(trans_data['corner_coords_small'], data, is_mask, index_image)
        # indexes_list.append(indexes)
        plotter(data) if debug_matplotlib else None
        #plotter(data)  # left for debug

        data_image = Image.fromarray(data)
        shape = diamond7.get_cornver_points_to_tuple(trans_data['corner_coords'],inverted=False)
        #shape2 = [0,0, shape[2][0], shape[3][1]]
        # best set for 2 1 diamonds
        # test_offset_x = 48
        # test_offset_y = 71 and #shape[0][1]//2-test_offset_y-1,
        #test_offset_x = int(48*6.1)
        #test_offset_y = int(71*2.1)
        # test_offset_x = 343
        # test_offset_y = 133
        test_offset_x = 343
        test_offset_y = 133
        # test_offset_x = int(48*3.5)
        # test_offset_y = int(70*0.9)
        # print(test_offset_x)
        # print(test_offset_y)

        # tiles=7
        r=0.5*math.sqrt(1.5)*diamond7.offset_x
        b=math.sqrt(0.15)*diamond7.offset_x
        print(r,b)
        shape2 = [
            trans_data['scaled_new_anchor'][0]-r,
            trans_data['scaled_new_anchor'][1]-b,
            trans_data['scaled_new_anchor'][0]+r,
            trans_data['scaled_new_anchor'][1]+b,

        ]



        # x=1440
        # off= 25
        # r=math.sqrt(5)/4*x+140+off
        # #b=math.sqrt(0.4)*r
        # b=math.sqrt(2)/4*x-60+off
        # print(r, b)
        #
        #
        # shape2 = [shape[1][0]//2-test_offset_x+48,
        #           shape[0][1]//2-test_offset_y-24,
        #           shape[3][0] +(shape[2][0]-shape[3][0])//2 + test_offset_x-48,
        #           shape[2][1]+(shape[3][1]-shape[2][1])//2 + test_offset_y+24]
        #
        # shape2 = [
        #     trans_data['scaled_new_anchor'][0]-r,
        #     trans_data['scaled_new_anchor'][1]-b,
        #     trans_data['scaled_new_anchor'][0]+r,
        #     trans_data['scaled_new_anchor'][1]+b,
        #
        # ]

        #elipsa gorna
        # shape2 = [shape[1][0]//2-test_offset_x+48,
        #           shape[0][1]//2-test_offset_y-24,
        #           shape[3][0] +(shape[2][0]-shape[3][0])//2 + test_offset_x-48-48,
        #           shape[2][1]+(shape[3][1]-shape[2][1])//2 + test_offset_y +24+24]
        # # dist = math.sqrt((trans_data['scaled_new_anchor'][0] - shape2[0])**2 + (trans_data['scaled_new_anchor'][1] - shape2[1])**2)
        # # angle = np.arcsin(shape2[1] / dist)
        # # np.cos(angle) / (shape2[3] - trans_data['scaled_new_anchor'][0])
        # #elipsa dolna
        # shape3 = [shape[1][0]//2-test_offset_x+48+48,
        #           shape[0][1]//2-test_offset_y-24-24,
        #           shape[3][0] +(shape[2][0]-shape[3][0])//2 + test_offset_x-48,
        #           shape[2][1]+(shape[3][1]-shape[2][1])//2 + test_offset_y +24]

        draw = ImageDraw.Draw(data_image)
        if not is_mask:
             draw.ellipse(shape2,  fill=None, outline="black", width=3)
        else:
             draw.ellipse(shape2,  fill=None, outline="white", width=3)

        # if not is_mask:
        #     draw.ellipse(shape3, fill=None, outline="green", width=3)
        # else:
        #     draw.ellipse(shape3, fill=None, outline="white", width=3)

        data_image.show()
        data = np.asarray(data_image)

        im3 = Image.fromarray(data, mode="RGB")
        result_file = os.path.join(output_dir, os.path.basename(filename))
        im3.save(result_file)
        idx+=1
    return indexes_list

def get_processing_orders_bushes(files_path_list, anchor_coordineses):
    calc_data_list = list()
    for idx, filename in enumerate(files_path_list):  # assuming gif
        if idx == 3:
            print("asd")
        im_loaded = Image.open(filename)
        data = np.asarray(im_loaded)
        calc_data_list.append(get_calc_data_bush(data, anchor_coordineses[idx]))
    return calc_data_list



def  get_calc_data_bush(img, anch):
    x, y = img.shape[1], img.shape[0]
    anch_x, anch_y = anch[0], anch[1]
    corner_coords = diamond7.get_cornver_points(anch)


    pad_x = get_diffs( corner_coords[0].x ,  corner_coords[2].x, x)
    anch_x += pad_x[0]
    new_corner_coords_x = diamond7.update_axis(corner_coords, pad_x[0])

    pad_y = get_diffs( corner_coords[1].y ,  corner_coords[3].y, y)
    anch_y += pad_y[0]
    new_corner_coords_y = diamond7.update_axis(new_corner_coords_x, pad_y[0], axis=1)
    corner_coords_small = diamond5.get_cornver_points((anch_x, anch_y))

    return {
        "resolution_org": img.shape,
        "resolution_pad_x": pad_x,
        "resolution_pad_y": pad_y,
        "scaled_new_anchor": (anch_x, anch_y),
        "old_anchor": (anch[0], anch[1]),
        "corner_coords": new_corner_coords_y,
        "corner_coords_small":corner_coords_small

    }

def get_diffs(left_top, right_bottom, img_size_axis):
    pad = [0, 0]
    if left_top <0:
        pad[0] = -left_top

    if right_bottom + pad[0] > img_size_axis:
        pad[1] = right_bottom - img_size_axis

    return pad



    # pad_x = [0, 0]
    # pad_y = [0, 0]
    #
    # left_bottom = corner_coords[0].x
    # right_top = corner_coords[2].x
    # if left_bottom <0:
    #     diff_x = - left_bottom
    #     anch_x += diff_x
    #     pad_x[0] = diff_x
    #
    # if right_top + diff_x > x:
    #     pad_x[1] = right_top - x
    #
    # new_corner_coords = update_axis(corner_coords, pad_x[0])

