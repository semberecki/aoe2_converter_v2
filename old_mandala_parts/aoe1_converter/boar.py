import glob
import math
import os
from collections import namedtuple

import numpy as np
from PIL import Image

from aoe1_converter.anchor_processor import get_slx_data, get_anchoros_from_image_chunks, save_anchor_org, save_anchor
from aoe1_converter.bushes_options import update_axis
from aoe1_converter.cropping_tools_expanded import pad_side, pad_and_crop
from aoe1_converter.expand_image import plotter, expand_images_and_slx
from aoe1_converter.processing_calculators import round_proper
from aoe1_converter.units import SLX_DEBUG, IMAGES_DEBUG

DEBUG_MATPLOTLIB_BUSHES= False


def generate_slx_file_from_csv():
    pass

def generate_csv_files_from_slx_file():
    pass

ICON="5896_floink_contour1_2.png"
ICON="5896_floink_contour2_0.png"
def expand_images_and_slx_boar(input_slx_file, input_image_dir,
                               output_slx_file, output_image_dir,
                               icon_path=ICON, icon_height = 182, icon_scale=0.70,
                               use_alpha=True):
    #icon height from top of image to anchor, 0.68
    #icon needs to be even
    # for this case 70 is 70pixels
    slx_data = get_slx_data(input_slx_file)
    files_org = [filename for filename in glob.glob(input_image_dir + '/*.bmp') if filename[-5] != "d"]
    files_masks = [filename for filename in glob.glob(input_image_dir + '/*.bmp') if filename[-5] == "d"]

    anchor_coordineses = get_anchoros_from_image_chunks(slx_data)
    # files_org = files_org[634:]
    # files_masks = files_masks[634:]
    # anchor_coordineses = anchor_coordineses[634:]

    icon, icon_mask, pig_data_alpha = get_icon(icon_path, icon_scale, use_alpha)
    calc_data = get_processing_orders_boar(files_org, anchor_coordineses, icon, icon_height)
    save_anchor(slx_data, calc_data, output_slx_file)

    # process_image_bushes(files_org, output_image_dir, calc_data)
    # process_image_bushes(files_masks, output_image_dir, calc_data, is_mask=True)
    process_image_boar_list(files_org, output_image_dir, calc_data, icon, pig_data_alpha)
    process_image_boar_list(files_masks, output_image_dir, calc_data, icon_mask, pig_data_alpha)


def option6_alpha(data, is_mask=False):
    def myfunc(r,g, b, a):
        if a <10:
            result = True
        else:
            result = False
        if not is_mask:
            return result
        else:
            return not result

    #y, x = np.meshgrid(np.arange(data.shape[0]), np.arange(data.shape[1]), indexing='ij')
    vfunc = np.vectorize(myfunc)
    fcn = vfunc(data[:, :, 0], data[:, :, 1], data[:, :, 2],  data[:, :, 3])
    indexes = np.where(fcn)
    return indexes

def option7_blue(data, is_mask=False):
    def myfunc(r,g, b, a):
        if r==0 and g== 0 and b == 255:
            result = True
        else:
            result = False
        if not is_mask:
            return result
        else:
            return not result

    #y, x = np.meshgrid(np.arange(data.shape[0]), np.arange(data.shape[1]), indexing='ij')
    vfunc = np.vectorize(myfunc)
    fcn = vfunc(data[:, :, 0], data[:, :, 1], data[:, :, 2],  data[:, :, 3])
    indexes = np.where(fcn)
    return indexes

def get_icon(pig_file ,scale, use_alpha):



    pig_loaded = Image.open(pig_file)

    if use_alpha:

        pig_y, pig_x = pig_loaded.size
        # pig_scaled = pig_loaded.resize((int(pig_y*scale), int(pig_x*scale)), Image.LANCZOS)
        # alpha = np.asarray(pig_scaled.split()[-1])

        new_pig_size = round_proper(pig_x * scale), round_proper(pig_y * scale)
        pig_loaded.thumbnail(new_pig_size)
        print("icon image size ", pig_loaded.size)
        if pig_loaded.size[0] % 2 != 0:
            raise Exception("x is not event")
        if pig_loaded.size[1] % 2 != 0:
            raise Exception("y is not event")

        #plotter(pig_loaded)
        pig_array = np.asarray(pig_loaded)

        rgb = pig_array[..., :3]

        # Create masks for the two RGB colors to exclude
        blue_mask = np.all(rgb == [0, 0, 255], axis=-1)
        black_mask = np.all(rgb == [0, 0, 0], axis=-1)

        # Combine masks: pixels NOT (0,0,255) and NOT (0,0,0)
        mask = ~(blue_mask | black_mask)

        # Set alpha to 224 where the mask is True
        pig_array[..., 3][mask] = 224



        return pig_array, None, None

    else:
        pig_loaded = pig_loaded.convert("RGBA")
        pig_y, pig_x = pig_loaded.size
        #pig_scaled = pig_loaded.resize((int(pig_y*scale), int(pig_x*scale)), Image.LANCZOS)
        #alpha = np.asarray(pig_scaled.split()[-1])

        new_pig_size = round_proper(pig_x*scale),round_proper(pig_y*scale)
        pig_loaded.thumbnail(new_pig_size)
        print("icon image size ", pig_loaded.size)
        if pig_loaded.size[0] % 2 != 0:
            raise Exception("x is not event")
        if pig_loaded.size[1] % 2 != 0:
            raise Exception("y is not event")

        pig_data = np.asarray(pig_loaded)
        ## for carry monk fix - wrong approach
        # pig_data_org =pig_data[:, :, np.newaxis]
        # pig_data_new = np.zeros((pig_loaded.size[1], pig_loaded.size[0], 4), dtype=np.uint8)
        # pig_data_new[:,:] = pig_data_org
        # pig_data = pig_data_new
        # pig_data = (pig_data * 255).astype(np.uint8)


        indexes = option6_alpha(pig_data)
        indexes_mask = option6_alpha(pig_data, is_mask=True)

        #adding colors if exist
        indexes_blue = option7_blue(pig_data)

        pig_data_alpha =  pig_data[...,3:]
        pig_data = pig_data[...,:3]
        pig_data[indexes] = np.array((255, 0, 255))
        pig_data_mask = np.copy(pig_data)
        pig_data_mask[indexes_mask] = np.array((255, 255, 255))
        pig_data_mask[indexes_blue] = np.array((0, 255, 0))

        #plotter(pig_data)
        #pig_data= pad_and_crop(pig_data[...,:3], 1, 1)
        #plotter(pig_data)
        return pig_data, pig_data_mask, pig_data_alpha

def process_image_boar_list(file_paths, output_dir, calc_data, icon, pig_data_alpha,
                            debug_matplotlib=DEBUG_MATPLOTLIB_BUSHES, input_indexes_list=None):
    idx =0

    for filename, trans_data in zip(file_paths, calc_data):
        im_loaded = Image.open(filename)
        data = np.asarray(im_loaded)
        #set_shadow(corner_coords, data)  # for testing
        #print(filename)
        data = pad_side(data, trans_data['resolution_pad_x'])
        data = pad_side(data, trans_data['resolution_pad_y'], x_padding=False)

        plotter(data) if debug_matplotlib else None


        image_half = round_proper(icon.shape[1] / 2)
        icon_start = trans_data['scaled_new_anchor'][0] - image_half
        icon_end =  trans_data['scaled_new_anchor'][0] + image_half
        paste= True
        if paste:
            data_image = Image.fromarray(data, mode="RGB")
            # #res = np.concatenate((icon, pig_data_alpha), axis=2)
            pig_data_alpha_squeeze = pig_data_alpha.squeeze()
            icon_image = Image.fromarray(icon)
            data_image.paste(icon_image, (icon_start, 0), Image.fromarray(pig_data_alpha_squeeze))
            im3=data_image
            #data_image.show()
        else:
            #plotter(data)  # left for debug
            data[0:icon.shape[0], icon_start:icon_end] = icon
            im3 = Image.fromarray(data, mode="RGB")
        #im3=data_image
        #plotter(im3)
        result_file = os.path.join(output_dir, os.path.basename(filename))
        im3.save(result_file)
        idx+=1



def get_processing_orders_boar(files_path_list, anchor_coordineses, icon, icon_height):
    calc_data_list = list()
    for idx, filename in enumerate(files_path_list):  # assuming gif
        im_loaded = Image.open(filename)
        data = np.asarray(im_loaded)
        if idx == 60:
            print("asd")
        calc_data_list.append(get_calc_data_boar(data, anchor_coordineses[idx],icon, icon_height))
    return calc_data_list

Point = namedtuple('Point', 'x y')


def get_cornver_points_side(anchor_coordines, offset_x, offset_y):
    p1 = Point(anchor_coordines[0] - offset_x, anchor_coordines[1])
    p2 = Point(anchor_coordines[0], anchor_coordines[1] - offset_y)
    p3 = Point(anchor_coordines[0] + offset_x, anchor_coordines[1])
    p4 = Point(anchor_coordines[0], anchor_coordines[1] + offset_y)
    return [p1, p2, p3, p4]

def get_calc_data_boar(img, anch, icon, icon_height):
    x, y = img.shape[1], img.shape[0]
    anch_x, anch_y = anch[0], anch[1]
    corner_coords = get_cornver_points_side(anch, offset_x=0, offset_y=icon_height)

    #pad_x = get_diffs(corner_coords[0].x, corner_coords[2].x, x)
    image_offset = anch_x + round_proper(icon.shape[1]/2)
    width_diff = image_offset - x
    if width_diff > 0:
        offset = width_diff
    else:
        offset = 0

    # for smaller images
    image_half = round_proper(icon.shape[1] / 2)
    check_if_offset_negative = anch_x - image_half
    offset_small=0
    while(check_if_offset_negative) < 0:
        offset_small +=1
        check_if_offset_negative += 1

    pad_x = [offset_small, offset]
    anch_x += pad_x[0]
    new_corner_coords_x = update_axis(corner_coords, pad_x[0])

    #pad_y = get_diffs(corner_coords[1].y, corner_coords[3].y, y)
    image_offset_y = icon_height-anch_y
    while image_offset_y < 0:
        image_offset_y+=1
    pad_y = [image_offset_y, 0]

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

def get_diffs(left_top, right_bottom, img_size_axis):
    pad = [0, 0]
    if left_top <0:
        pad[0] = -left_top

    if right_bottom + pad[0] > img_size_axis:
        pad[1] = right_bottom - img_size_axis

    return pad

