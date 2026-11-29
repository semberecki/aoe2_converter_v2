import glob
import os

import numpy as np
from PIL import Image, ImageDraw

from aoe1_converter.anchor_processor import get_slx_data, get_anchoros_from_image_chunks, save_anchor
from aoe1_converter.bushes_options import option5_where, Point
from aoe1_converter.mandala_options2 import diamond7, diamond5, diamond0, diamond8, diamond10, diamond4, diamond3, \
    diamond2_5, diamond1_5, diamond6
from aoe1_converter.mandala_options2_drawing_ellipse import draw_ellipse_perspective
from aoe1_converter.mandala_options2_drawing_grid import get_draw_filling_grid_lines, draw_support_lines
from aoe1_converter.cropping_tools_expanded import pad_side
from aoe1_converter.expand_image import plotter

DEBUG_MATPLOTLIB_BUSHES = False

shadow_color_mask = (255, 0, 0)
#shadow_color_mask = "white"


def expand_images_and_slx_farms_mill(input_slx_file, input_image_dir,
                                  output_slx_file, output_image_dir):

    slx_data = get_slx_data(input_slx_file)
    files_org = [filename for filename in glob.glob(input_image_dir + '/*.bmp') if filename[-5] != "d" and filename[-7:-4] != "dmg"]
    files_masks = [filename for filename in glob.glob(input_image_dir + '/*.bmp') if filename[-5] == "d"]
    files_dmg = [filename for filename in glob.glob(input_image_dir + '/*.bmp') if filename[-7:-4] == "dmg"]

    anchor_coordineses = get_anchoros_from_image_chunks(slx_data)

    calc_data = get_processing_orders_bushes(files_org, anchor_coordineses)
    save_anchor(slx_data, calc_data, output_slx_file)

    indexes_list = process_image_bushes_list(files_org, output_image_dir, calc_data)
    process_image_bushes_list(files_masks, output_image_dir, calc_data, is_mask=True, input_indexes_list=indexes_list)
    process_image_bushes_list(files_dmg, output_image_dir, calc_data, is_mask=True, input_indexes_list=indexes_list,
                              is_dmg=True)

    # init_file=True
    # idx=0
    # for file_org, file_mask, file_dmg in zip(files_org, files_masks, files_dmg):
    #     anchor_coordineses = get_anchoros_from_image_chunks(slx_data)
    #
    #     calc_data = get_processing_orders_bushes([file_org], anchor_coordineses)
    #     init_file= save_anchor(slx_data, calc_data, output_slx_file, init_file=init_file, idx=idx)
    #
    #     indexes_list = process_image_bushes_list([file_org], output_image_dir, calc_data)
    #     process_image_bushes_list([file_mask], output_image_dir, calc_data, is_mask=True, input_indexes_list=indexes_list)
    #     process_image_bushes_list([file_dmg], output_image_dir, calc_data, is_mask=True, input_indexes_list=indexes_list, is_dmg=True)
    #     idx+=1

def get_processing_orders_bushes(files_path_list, anchor_coordineses):
    calc_data_list = list()
    for idx, filename in enumerate(files_path_list):  # assuming gif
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

DEBUG_SUPPORT_BORDERS = False ## small borders, yes
SMALL_BORDERS = True ## small borders, yes
def get_calc_data_bush(img, anch, small_borders=SMALL_BORDERS):
    x, y = img.shape[1], img.shape[0]
    anch_x, anch_y = anch[0], anch[1]
    if not small_borders:
        corner_coords = diamond4.get_cornver_points_ellipse(anch)
    else:
        corner_coords = diamond4.get_cornver_points(anch)

    pad_x = get_diffs(corner_coords[0].x, corner_coords[2].x, x)
    anch_x += pad_x[0]
    new_corner_coords_x = diamond6.update_axis(corner_coords, pad_x[0])

    pad_y = get_diffs(corner_coords[1].y, corner_coords[3].y, y)
    anch_y += pad_y[0]
    new_corner_coords_y = diamond6.update_axis(new_corner_coords_x, pad_y[0], axis=1)
    corner_coords_small = diamond4.get_cornver_points((anch_x, anch_y))

    corner_coords_0 = diamond0.get_cornver_points((anch_x, anch_y))
    corner_coords_3 = diamond1_5.get_cornver_points((anch_x, anch_y))
    corner_coords_4 = diamond4.get_cornver_points((anch_x, anch_y))
    corner_coords_7 = diamond7.get_cornver_points((anch_x, anch_y))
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
        "corner_coords_3": corner_coords_3,
        # "corner_coords_8": corner_coords_8,
        # "corner_coords_9": corner_coords_9,
        # "corner_coords_10": corner_coords_10,

    }




def process_image_bushes_list(file_paths, output_dir, calc_data, is_mask=False,
                              debug_matplotlib=DEBUG_MATPLOTLIB_BUSHES, input_indexes_list=None, is_dmg=False):
    # if indexes_list is None:
    indexes_list = list()
    index_image = None
    idx = 0
    for filename, trans_data in zip(file_paths, calc_data):
        im_loaded = Image.open(filename)
        data = np.asarray(im_loaded)

        #trans_data['resolution_pad_x'][1] = trans_data['resolution_pad_x'][1]+20
        data = pad_side(data, trans_data['resolution_pad_x'])
        data = pad_side(data, trans_data['resolution_pad_y'], x_padding=False)

        plotter(data) if debug_matplotlib else None
        #plotter(data)  # left for debug

        data_image = Image.fromarray(data)
        draw = ImageDraw.Draw(data_image)
        #data_image.show()
        draw_support=DEBUG_SUPPORT_BORDERS
        #plotter(data)
        if input_indexes_list is not None:
            index_image = input_indexes_list[idx]
        if not is_dmg:
            #indexes = draw_points_farms(data, is_mask, trans_data, index_image)
            indexes = draw_points_farms_inverse(data, is_mask, trans_data, index_image)
            indexes_list.append(indexes)
            data_image = Image.fromarray(data)
            draw = ImageDraw.Draw(data_image)
        #plotter(data) ## uncomment this
        #if draw_support:

        #    shape3_anchor, shape3_anchor2 = draw_support_lines(data, draw, trans_data)


        # shape10 = diamond6.get_ellipse_shape(trans_data)
        # tile_border= get_draw_filling_grid_lines(6, trans_data)

        # shape8 = diamond8.get_ellipse_shape(trans_data)
        # tile_border8= get_draw_filling_grid_lines(8, trans_data)

        if not is_dmg:
            if not is_mask:
                pass
                #draw_farm_grids(draw, trans_data)

                # if draw_support:
                #     draw.line(shape3_anchor, fill="green", width=1)
                #     draw.line(shape3_anchor2, fill="green", width=1)
                #     draw.line(shape10[0], fill="green", width=1)
                # old testing
                # draw.ellipse(shape2b, fill=None,outline="green", width=1)
                # draw.ellipse(shape7[0], fill=None,outline="green", width=1)

                # draw_ellipse_perspective(draw, shape10, tile_border)
                #draw_ellipse_perspective(draw, shape8, tile_border8, color=(0,204,204), freq=2, dotted=True)
                #draw_ellipse_perspective(draw, shape10, tile_border8, freq=2, dotted=True)
                #data_image.show()
            else:
                pass
                #draw_farm_grids(draw, trans_data, color=shadow_color_mask)

                # old testing
                # draw.ellipse(shape2,  fill=None, outline="white", width=1)
                # draw.arc(shape2b, start=-45, end=45, fill="white", width=3)
                # draw.arc(shape2c, start=-135, end=-45, fill="white", width=3)
                # draw_ellipse_perspective(draw, shape7, tile_border, color=shadow_color_mask)
                # draw_ellipse_perspective(draw, shape8, tile_border8, color=shadow_color_mask, freq=2, dotted=True)
                #data_image.show()

            if draw_support:
                data_image.show()

        #data = np.asarray(data_image)

        im3 = Image.fromarray(data, mode="RGB")
        result_file = os.path.join(output_dir, os.path.basename(filename))
        im3.save(result_file)
        idx += 1
    return indexes_list


def draw_points_farms(data, is_mask, trans_data, index_image):
    off_x = 96 + 2 * 96
    off_y = 48 + 1 * 48
    corner_coords_3_1 = get_corner_coords_3_1(off_x, off_y, trans_data)

    indexes_list = np.array([])
    indexes =diamond1_5.option5_where(corner_coords_3_1, data, is_mask, index_image)
    if not is_mask:
        indexes_list = indexes


    off_x = 96 + 5 * 96
    off_y = 48 -2 * 48
    corner_coords_3_1 = get_corner_coords_3_1(off_x, off_y, trans_data)
    indexes =diamond1_5.option5_where(corner_coords_3_1, data, is_mask, index_image)
    if not is_mask:
        indexes_list= np.concatenate((indexes_list[0],indexes[0])), np.concatenate((indexes_list[1],indexes[1]))


    off_x = 96 + 1 * 96
    off_y = 48 -4 * 48
    corner_coords_3_1 = get_corner_coords_3_1(off_x, off_y, trans_data)
    indexes =diamond1_5.option5_where(corner_coords_3_1, data, is_mask, index_image)
    if not is_mask:
        indexes_list= np.concatenate((indexes_list[0],indexes[0])), np.concatenate((indexes_list[1],indexes[1]))

    off_x = 96 - 2 * 96
    off_y = 48 - 7 * 48
    corner_coords_3_1 = get_corner_coords_3_1(off_x, off_y, trans_data)
    indexes =diamond1_5.option5_where(corner_coords_3_1, data, is_mask, index_image)
    if not is_mask:
        indexes_list= np.concatenate((indexes_list[0],indexes[0])), np.concatenate((indexes_list[1],indexes[1]))

    off_x = 96 - 4 * 96
    off_y = 48 - 3 * 48
    corner_coords_3_1 = get_corner_coords_3_1(off_x, off_y, trans_data)
    indexes =diamond1_5.option5_where(corner_coords_3_1, data, is_mask, index_image)
    if not is_mask:
        indexes_list= np.concatenate((indexes_list[0],indexes[0])), np.concatenate((indexes_list[1],indexes[1]))

    off_x = 96 - 7 * 96
    off_y = 48  + 0 * 48
    corner_coords_3_1 = get_corner_coords_3_1(off_x, off_y, trans_data)
    indexes =diamond1_5.option5_where(corner_coords_3_1, data, is_mask, index_image)
    if not is_mask:
        indexes_list= np.concatenate((indexes_list[0],indexes[0])), np.concatenate((indexes_list[1],indexes[1]))

    off_x = 96 - 3 * 96
    off_y = 48  + 2 * 48
    corner_coords_3_1 = get_corner_coords_3_1(off_x, off_y, trans_data)
    indexes =diamond1_5.option5_where(corner_coords_3_1, data, is_mask, index_image)
    if not is_mask:
        indexes_list= np.concatenate((indexes_list[0],indexes[0])), np.concatenate((indexes_list[1],indexes[1]))
    #plotter(data)
    off_x = 96 - 0 * 96
    off_y = 48 + 5 * 48
    corner_coords_3_1 = get_corner_coords_3_1(off_x, off_y, trans_data)
    indexes =diamond1_5.option5_where(corner_coords_3_1, data, is_mask, index_image)
    if not is_mask:
        indexes_list= np.concatenate((indexes_list[0],indexes[0])), np.concatenate((indexes_list[1],indexes[1]))
    return indexes_list

def draw_points_farms_inverse(data, is_mask, trans_data, index_image):
    off_x = 96 + 1 * 96
    off_y = 48 + 2  * 48
    corner_coords_3_1 = get_corner_coords_3_1(off_x, off_y, trans_data)

    indexes_list = np.array([])
    indexes =diamond1_5.option5_where(corner_coords_3_1, data, is_mask, index_image)
    if not is_mask:
        indexes_list = indexes


    off_x = 96 + 5 * 96
    off_y = 48 -0 * 48
    corner_coords_3_1 = get_corner_coords_3_1(off_x, off_y, trans_data)
    indexes =diamond1_5.option5_where(corner_coords_3_1, data, is_mask, index_image)
    if not is_mask:
        indexes_list= np.concatenate((indexes_list[0],indexes[0])), np.concatenate((indexes_list[1],indexes[1]))


    off_x = 96 + 2 * 96
    off_y = 48 -3 * 48
    corner_coords_3_1 = get_corner_coords_3_1(off_x, off_y, trans_data)
    indexes =diamond1_5.option5_where(corner_coords_3_1, data, is_mask, index_image)
    if not is_mask:
        indexes_list= np.concatenate((indexes_list[0],indexes[0])), np.concatenate((indexes_list[1],indexes[1]))

    off_x = 96 - 0 * 96
    off_y = 48 - 7 * 48
    corner_coords_3_1 = get_corner_coords_3_1(off_x, off_y, trans_data)
    indexes =diamond1_5.option5_where(corner_coords_3_1, data, is_mask, index_image)
    if not is_mask:
        indexes_list= np.concatenate((indexes_list[0],indexes[0])), np.concatenate((indexes_list[1],indexes[1]))

    off_x = 96 - 3 * 96
    off_y = 48 - 4 * 48
    corner_coords_3_1 = get_corner_coords_3_1(off_x, off_y, trans_data)
    indexes =diamond1_5.option5_where(corner_coords_3_1, data, is_mask, index_image)
    if not is_mask:
        indexes_list= np.concatenate((indexes_list[0],indexes[0])), np.concatenate((indexes_list[1],indexes[1]))

    off_x = 96 - 7 * 96
    off_y = 48   -2 * 48
    corner_coords_3_1 = get_corner_coords_3_1(off_x, off_y, trans_data)
    indexes =diamond1_5.option5_where(corner_coords_3_1, data, is_mask, index_image)
    if not is_mask:
        indexes_list= np.concatenate((indexes_list[0],indexes[0])), np.concatenate((indexes_list[1],indexes[1]))

    off_x = 96 - 4 * 96
    off_y = 48  + 1 * 48
    corner_coords_3_1 = get_corner_coords_3_1(off_x, off_y, trans_data)
    indexes =diamond1_5.option5_where(corner_coords_3_1, data, is_mask, index_image)
    if not is_mask:
        indexes_list= np.concatenate((indexes_list[0],indexes[0])), np.concatenate((indexes_list[1],indexes[1]))
    #plotter(data)
    off_x = 96 - 2 * 96
    off_y = 48 + 5 * 48
    corner_coords_3_1 = get_corner_coords_3_1(off_x, off_y, trans_data)
    indexes =diamond1_5.option5_where(corner_coords_3_1, data, is_mask, index_image)
    if not is_mask:
        indexes_list= np.concatenate((indexes_list[0],indexes[0])), np.concatenate((indexes_list[1],indexes[1]))
    return indexes_list
def get_corner_coords_3_1(off_x, off_y, trans_data):
    corner_coords_3_1 = [
        Point(trans_data['corner_coords_3'][0].x + off_x, trans_data['corner_coords_3'][0].y + off_y),
        Point(trans_data['corner_coords_3'][1].x + off_x, trans_data['corner_coords_3'][1].y + off_y),
        Point(trans_data['corner_coords_3'][2].x + off_x, trans_data['corner_coords_3'][2].y + off_y),
        Point(trans_data['corner_coords_3'][3].x + off_x, trans_data['corner_coords_3'][3].y + off_y)]
    return corner_coords_3_1


def draw_farm_grids(draw, trans_data,   color = "black"):
    off_x = 96 + 3 * 96
    off_y = 48 + 2 * 48
    width=3
    tile3 = [(trans_data['corner_coords_3'][0].x + off_x, trans_data['corner_coords_3'][0].y + off_y),
             (trans_data['corner_coords_3'][1].x + off_x, trans_data['corner_coords_3'][1].y + off_y),
             (trans_data['corner_coords_3'][2].x + off_x, trans_data['corner_coords_3'][2].y + off_y),
             (trans_data['corner_coords_3'][3].x + off_x, trans_data['corner_coords_3'][3].y + off_y)]

    draw.polygon(tile3, fill=None, outline=color, width=width)

    off_x = 96 + 5 * 96
    off_y = 48 -2 * 48
    tile3 = [(trans_data['corner_coords_3'][0].x + off_x, trans_data['corner_coords_3'][0].y + off_y),
             (trans_data['corner_coords_3'][1].x + off_x, trans_data['corner_coords_3'][1].y + off_y),
             (trans_data['corner_coords_3'][2].x + off_x, trans_data['corner_coords_3'][2].y + off_y),
             (trans_data['corner_coords_3'][3].x + off_x, trans_data['corner_coords_3'][3].y + off_y)]
    draw.polygon(tile3, fill=None, outline=color, width=width)

    off_x = 96 + 2 * 96
    off_y = 48 -5 * 48
    tile3 = [(trans_data['corner_coords_3'][0].x + off_x, trans_data['corner_coords_3'][0].y + off_y),
             (trans_data['corner_coords_3'][1].x + off_x, trans_data['corner_coords_3'][1].y + off_y),
             (trans_data['corner_coords_3'][2].x + off_x, trans_data['corner_coords_3'][2].y + off_y),
             (trans_data['corner_coords_3'][3].x + off_x, trans_data['corner_coords_3'][3].y + off_y)]
    draw.polygon(tile3, fill=None, outline=color, width=width)

    off_x = 96 - 2 * 96
    off_y = 48 - 7 * 48
    tile3 = [(trans_data['corner_coords_3'][0].x + off_x, trans_data['corner_coords_3'][0].y + off_y),
             (trans_data['corner_coords_3'][1].x + off_x, trans_data['corner_coords_3'][1].y + off_y),
             (trans_data['corner_coords_3'][2].x + off_x, trans_data['corner_coords_3'][2].y + off_y),
             (trans_data['corner_coords_3'][3].x + off_x, trans_data['corner_coords_3'][3].y + off_y)]
    draw.polygon(tile3, fill=None, outline=color, width=width)

    off_x = 96 - 5 * 96
    off_y = 48 - 4 * 48
    tile3 = [(trans_data['corner_coords_3'][0].x + off_x, trans_data['corner_coords_3'][0].y + off_y),
             (trans_data['corner_coords_3'][1].x + off_x, trans_data['corner_coords_3'][1].y + off_y),
             (trans_data['corner_coords_3'][2].x + off_x, trans_data['corner_coords_3'][2].y + off_y),
             (trans_data['corner_coords_3'][3].x + off_x, trans_data['corner_coords_3'][3].y + off_y)]
    draw.polygon(tile3, fill=None, outline=color, width=width)

    off_x = 96 - 7 * 96
    off_y = 48  + 0 * 48
    tile3 = [(trans_data['corner_coords_3'][0].x + off_x, trans_data['corner_coords_3'][0].y + off_y),
             (trans_data['corner_coords_3'][1].x + off_x, trans_data['corner_coords_3'][1].y + off_y),
             (trans_data['corner_coords_3'][2].x + off_x, trans_data['corner_coords_3'][2].y + off_y),
             (trans_data['corner_coords_3'][3].x + off_x, trans_data['corner_coords_3'][3].y + off_y)]
    draw.polygon(tile3, fill=None, outline=color, width=width)


    off_x = 96 - 4 * 96
    off_y = 48  + 3 * 48
    tile3 = [(trans_data['corner_coords_3'][0].x + off_x, trans_data['corner_coords_3'][0].y + off_y),
             (trans_data['corner_coords_3'][1].x + off_x, trans_data['corner_coords_3'][1].y + off_y),
             (trans_data['corner_coords_3'][2].x + off_x, trans_data['corner_coords_3'][2].y + off_y),
             (trans_data['corner_coords_3'][3].x + off_x, trans_data['corner_coords_3'][3].y + off_y)]
    draw.polygon(tile3, fill=None, outline=color, width=width)


    off_x = 96 - 0 * 96
    off_y = 48 + 5 * 48
    tile3 = [(trans_data['corner_coords_3'][0].x + off_x, trans_data['corner_coords_3'][0].y + off_y),
             (trans_data['corner_coords_3'][1].x + off_x, trans_data['corner_coords_3'][1].y + off_y),
             (trans_data['corner_coords_3'][2].x + off_x, trans_data['corner_coords_3'][2].y + off_y),
             (trans_data['corner_coords_3'][3].x + off_x, trans_data['corner_coords_3'][3].y + off_y)]
    draw.polygon(tile3, fill=None, outline=color, width=width)

