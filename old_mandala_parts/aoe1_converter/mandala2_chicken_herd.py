import glob
import os

import numpy as np
from PIL import Image, ImageDraw

from aoe1_converter.anchor_processor import get_slx_data, get_anchoros_from_image_chunks, save_anchor, save_anchor_org
from aoe1_converter.boar_sld_converter import get_slx_data_from_sld_csv, set_sld_to_csv, get_new_slx_data
from aoe1_converter.mandala_options2 import diamond7, diamond5, diamond0, diamond8, diamond3, diamond2_5, diamond2, \
    diamond1, diamond0_5, diamond0_25
from aoe1_converter.mandala_options2_drawing_ellipse import draw_ellipse_perspective, \
    draw_ellipse_perspective_conditional
from aoe1_converter.mandala_options2_drawing_grid import get_draw_filling_grid_lines, draw_support_lines
from aoe1_converter.cropping_tools_expanded import pad_side, pad_side_alpha
from aoe1_converter.expand_image import plotter

DEBUG_MATPLOTLIB_BUSHES = False
diamond_used = diamond0_25
#diamond_used = diamond3
shadow_color_mask = (255, 0, 0)
#shadow_color_mask = "white"
shadow_alpha = 50
player_mask = (0,0,255,255)

def expand_images_and_slx_mandala_chicken_herd_sld(input_dir, output_dir, save_output_slx=True, generate_slx_file=False):



    slx_data = get_slx_data_from_sld_csv(input_dir)
    files_org = [filename for filename in glob.glob(input_dir + '/*.png') if filename[-5] != "d"]

    # saves original slx file
    if generate_slx_file:
        save_anchor_org(slx_data,os.path.join(input_dir, slx_data['output_prefix']+".slx"  ))

    anchor_coordineses = get_anchoros_from_image_chunks(slx_data)

    calc_data = get_processing_orders_bushes(files_org, anchor_coordineses)
    # save if new slx file for further processing if needed

    os.mkdir(output_dir)
    if save_output_slx:
        save_anchor(slx_data, calc_data, os.path.join(output_dir, slx_data['output_prefix']+".slx" ))

    new_slx_data = get_new_slx_data(slx_data, calc_data)
    set_sld_to_csv(new_slx_data,output_dir)

    indexes_list = process_image_bushes_list_sld(files_org, output_dir, calc_data)

def get_processing_orders_bushes(files_path_list, anchor_coordineses):
    calc_data_list = list()
    for idx, filename in enumerate(files_path_list):  # assuming gif
        if idx == 16:
            print("asd")
        im_loaded = Image.open(filename)
        data = np.asarray(im_loaded)
        calc_data_list.append(get_calc_data_bush(data, anchor_coordineses[idx]))
    return calc_data_list


def get_diffs(left_top, right_bottom, img_size_axis):
    pad = [0, 0]
    if left_top < 0:
        pad[0] = -left_top

    if right_bottom + pad[0] > img_size_axis:
        pad[1] = right_bottom - img_size_axis

    return pad

DEBUG_SUPPORT_BORDERS = False
def get_calc_data_bush(img, anch, small_borders=DEBUG_SUPPORT_BORDERS):

    x, y = img.shape[1], img.shape[0]
    anch_x, anch_y = anch[0], anch[1]
    if not small_borders:
        corner_coords = diamond_used.get_cornver_points_ellipse(anch)
    else:
        corner_coords = diamond_used.get_cornver_points(anch)

    pad_x = get_diffs(corner_coords[0].x, corner_coords[2].x, x)
    anch_x += pad_x[0]
    #pad_x[0] +=30
    new_corner_coords_x = diamond_used.update_axis(corner_coords, pad_x[0])

    pad_y = get_diffs(corner_coords[1].y, corner_coords[3].y, y)
    anch_y += pad_y[0]
    new_corner_coords_y = diamond_used.update_axis(new_corner_coords_x, pad_y[0], axis=1)
    corner_coords_small = diamond5.get_cornver_points((anch_x, anch_y))

    corner_coords_0 = diamond0.get_cornver_points((anch_x, anch_y))
    corner_coords_7 = diamond7.get_cornver_points((anch_x, anch_y))
    #corner_coords_3 = diamond3.get_cornver_points((anch_x, anch_y))
    # corner_coords_9 = diamond9.get_cornver_points((anch_x, anch_y))
    # corner_coords_10 = diamond10.get_cornver_points((anch_x, anch_y))

    return {
        "resolution_org": img.shape,
        "resolution_pad_x": pad_x,
        "resolution_pad_y": pad_y,
        "scaled_new_anchor": (anch_x, anch_y),
        "old_anchor": (anch[0], anch[1]),
        "corner_coords": new_corner_coords_y,
        "corner_coords_small": corner_coords_small,
        "corner_coords_0": corner_coords_0,
        "corner_coords_7": corner_coords_7,
        #"corner_coords_3": corner_coords_3,
        # "corner_coords_8": corner_coords_8,
        # "corner_coords_9": corner_coords_9,
        # "corner_coords_10": corner_coords_10,

    }




def process_image_bushes_list_sld(file_paths, output_dir, calc_data, is_mask=False,
                              debug_matplotlib=DEBUG_MATPLOTLIB_BUSHES, input_indexes_list=None):
    # if indexes_list is None:
    indexes_list = list()
    idx = 0
    for filename, trans_data in zip(file_paths, calc_data):
        im_loaded = Image.open(filename)
        data = np.asarray(im_loaded)

        if idx ==16:
            aa=2

        data = pad_side_alpha(data, trans_data['resolution_pad_x'], trans_data['resolution_pad_y'])


        plotter(data) if debug_matplotlib else None
        #data2= pad_side(data, [0, trans_data['resolution_pad_y'][1]], x_padding=False)
        # plotter(data)  # left for debug

        data_image = Image.fromarray(data)
        draw = ImageDraw.Draw(data_image)

        draw_support=DEBUG_SUPPORT_BORDERS

        if draw_support:
            shape3_anchor, shape3_anchor2 = draw_support_lines(data, draw, trans_data)


        shape7 = diamond_used.get_ellipse_shape(trans_data)
        # tile_border= get_draw_filling_grid_lines(0.15625, trans_data, offset1=0)
        # this is not needed but it does not mess anything
        tile_border= get_draw_filling_grid_lines(3, trans_data, offset1=0)

        # shape8 = diamond8.get_ellipse_shape(trans_data)
        # tile_border8= get_draw_filling_grid_lines(8, trans_data)



        if not is_mask:
            if draw_support:
                draw.line(shape3_anchor, fill="green", width=1)
                draw.line(shape3_anchor2, fill="green", width=1)
                draw.line(shape7[0], fill="green", width=1)
            # old testing
            # draw.ellipse(shape2b, fill=None,outline="green", width=1)
            # draw.ellipse(shape7[0], fill=None,outline="green", width=1)

            draw_ellipse_perspective_conditional(draw, shape7, tile_border,color=player_mask, draw_lines=True)
            #draw_ellipse_perspective(draw, shape8, tile_border8, color=(0,204,204), freq=2, dotted=True)
            #draw_ellipse_perspective(draw, shape8, tile_border8, freq=2, dotted=True)
            #data_image.show()
        else:
            # old testing
            # draw.ellipse(shape2,  fill=None, outline="white", width=1)
            # draw.arc(shape2b, start=-45, end=45, fill="white", width=3)
            # draw.arc(shape2c, start=-135, end=-45, fill="white", width=3)

            draw_ellipse_perspective(draw, shape7, tile_border, color=shadow_color_mask, draw_lines=True)
            #draw_ellipse_perspective(draw, shape8, tile_border8, color=shadow_color_mask, freq=2, dotted=True)
            #data_image.show()

        if draw_support:
            data_image.show()

        data = np.asarray(data_image)

        im3 = Image.fromarray(data, mode="RGBA")
        result_file = os.path.join(output_dir, os.path.basename(filename))
        im3.save(result_file)
        idx += 1
    return indexes_list


