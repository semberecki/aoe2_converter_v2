import glob
import os

from PIL import Image

from aoe1_converter.anchor_processor import get_slx_data, get_anchoros_from_image_chunks, save_anchor
from aoe1_converter.cropping_tools_expanded import pad_image_to_resolution, perform_shift, perform_inverse_shift, \
    crop_padding
from aoe1_converter.globals import SCALE
from aoe1_converter.processing_calculators import get_calc_data

import numpy as np

adaptive_step = True
res_step_no_residue_period = 50
import matplotlib.pyplot as plt

DEBUG_MATPLOTLIB = False
def expand_images_and_slx(input_slx_file, temp_slx_file, output_slx_file,
                          aoe1x4_input_dir, temp_image_dir, aoe2x2_output_dir,
                          threshold1=200, threshold2=200, fixed_resolution=False):
    slx_data = get_slx_data(input_slx_file)
    anchor_coordineses = get_anchoros_from_image_chunks(slx_data)

    files_org = [filename for filename in glob.glob(aoe1x4_input_dir + '/*.bmp') if filename[-5] != "d"]
    files_masks = [filename for filename in glob.glob(aoe1x4_input_dir + '/*.bmp') if filename[-5] == "d"]

    calc_data = get_processing_orders(files_org, anchor_coordineses,  threshold1, threshold2, fixed_resolution )

    save_anchor(slx_data, calc_data, output_slx_file)
    if temp_slx_file:
        save_anchor(slx_data, calc_data, temp_slx_file, is_temp=True)

    process_image(files_org, aoe2x2_output_dir, calc_data, temp_image_dir)
    process_image(files_masks, aoe2x2_output_dir, calc_data)


def get_processing_orders(files_path_list, anchor_coordineses, res_x, res_y,fixed_resolution ):
    calc_data_list = list()
    for idx, filename in enumerate(files_path_list):  # assuming gif
        if idx+1==11:
            print("w")
        im_loaded = Image.open(filename)
        data = np.asarray(im_loaded)
        calc_data = get_calc_data(data, anchor_coordineses[idx],  res_x, res_y,fixed_resolution)
        # TODO this upper is not neccessary?
        #calc_data["idx"] = idx
        calc_data_list.append(get_calc_data(data, anchor_coordineses[idx]))
        print(idx+1, calc_data)
    return calc_data_list


def plotter(img):
    plt.imshow(img)
    plt.show()


def process_image(file_paths, output_dir, calc_data, temp_image_dir=None, debug_matplotlib=DEBUG_MATPLOTLIB):
    for filename, trans_data in zip(file_paths, calc_data):
        im_loaded = Image.open(filename)
        data = np.asarray(im_loaded)
        plotter(im_loaded) if debug_matplotlib else None

        new_data = pad_image_to_resolution(data, trans_data['resolution_padded'])
        plotter(new_data) if debug_matplotlib else None

        new_data = perform_shift(new_data, trans_data['diffs'][0], axis=0)
        new_data = perform_shift(new_data, trans_data['diffs'][1], axis=1)
        plotter(new_data) if debug_matplotlib else None

        im_transformed = Image.fromarray(new_data, mode="RGB")
        im2 = im_transformed.resize((trans_data['resolution_scaled'][1], trans_data['resolution_scaled'][0]),
                                    Image.LANCZOS)

        # inverse processing for padding removing
        im2_array = np.asarray(im2)

        im2_array = perform_inverse_shift(im2_array,  trans_data['diffs'][0], axis=0, scale=SCALE)
        im2_array = perform_inverse_shift(im2_array,  trans_data['diffs'][1], axis=1, scale=SCALE )
        plotter(im2_array) if debug_matplotlib else None

        im2_array = crop_padding(im2_array,  trans_data['resolution_padded'],  trans_data['resolution_org'], SCALE)
        plotter(im2_array) if debug_matplotlib else None
        im3 = Image.fromarray(im2_array, mode="RGB")

        result_file = os.path.join(output_dir, os.path.basename(filename))
        im3.save(result_file)

        if temp_image_dir:
            temp_result_file = os.path.join(temp_image_dir, os.path.basename(filename))
            im_transformed.save(temp_result_file)




