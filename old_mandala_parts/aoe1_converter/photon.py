import glob
import os
from collections import namedtuple

import matplotlib
import numpy as np
from PIL import Image, ImageEnhance
from matplotlib import pyplot as plt

from aoe1_converter.anchor_processor import get_slx_data, get_anchoros_from_image_chunks, save_anchor_org, save_anchor
from aoe1_converter.bushes_options import set_shadow, get_cornver_points, option4_where, runtime_avg, update_axis
from aoe1_converter.cropping_tools_expanded import pad_image_to_resolution, pad_side
from aoe1_converter.expand_image import plotter

DEBUG_MATPLOTLIB_PHOTON= True

def expand_images_and_slx_photon(input_image_dir, output_image_dir, dds=False):

    if dds:
        extension="dds"
    else:
        extension="bmp"
    files_org = [filename for filename in glob.glob(input_image_dir + '/*.' + extension) if filename[-5] != "d"]
    files_masks = [filename for filename in glob.glob(input_image_dir + '/*.' + extension) if filename[-5] == "d"]

    if dds:
        files_masks=files_org
    process_image_photon(files_org, files_masks, output_image_dir, dds)


def process_image_photon(files_org, files_masks, output_dir, dds, debug_matplotlib=DEBUG_MATPLOTLIB_PHOTON):
    for file_name, file_mask_name in zip(files_org, files_masks):


        #file_name = "photon_in/u_arc_photonman_idleA_x2\\u_arc_photonman_idleA_x2_0454.bmp"
        #file_mask_name = "photon_in/u_arc_photonman_idleA_x2\\u_arc_photonman_idleA_x2_0454d.bmp"
        im_loaded = Image.open(file_name)
        im_loaded_hsv = im_loaded.convert(mode="HSV")
        im_loaded_mask = Image.open(file_mask_name)
        data = np.asarray(im_loaded)
        data_mask = np.asarray(im_loaded_mask)
        data_hsv = np.asarray(im_loaded_hsv)


        filter = ImageEnhance.Brightness(Image.fromarray(data))
        image_increased_brightness = filter.enhance(1.25)
        data_increased_brightness = np.asarray(image_increased_brightness)
        data_increased_brightness_hsv = np.asarray(image_increased_brightness.convert(mode="HSV"))

        data_increased_brightness = data
        data_increased_brightness_hsv = data_hsv


        data_hsv_first = data_increased_brightness[:, :, 0]
        #plotter(data_increased_brightness) if debug_matplotlib else None
        #plotter(data_hsv_first) if debug_matplotlib else None

        for j in range(data.shape[0]):
            for i in range(data.shape[1]):
                pixels = list(data_increased_brightness[j, i, :])
                pixels_hsv = list(data_increased_brightness_hsv[j, i, :])
                thresh= 1
                thresh_hsv= 225
                was_inc= False
                if pixels_hsv[2] >= thresh_hsv and (thresh <= pixels[0] and thresh <= pixels[1] and thresh <= pixels[2]):
                    if dds:
                        data_increased_brightness[j, i, :] = np.array([0,0,0,0])
                    else:
                        data_mask[j, i, :] =  np.array([0, 255, 0])
                        data_increased_brightness[j, i, :] =  np.array([40, 40, 255])
                        was_inc = True
                    #data_increased_brightness[j, i, :] =  np.array([0, 255, 0])
                    #data_hsv_first[j, i] =  255
                dec = -100
                if pixels[0] +dec >0 and pixels[1]  +dec >0 and pixels[2]  +dec >0 and not was_inc:
                    data_increased_brightness[j, i, :] =data_increased_brightness[j, i, :] +dec
                # thresh = 255
                # thresh_hsv = 250
                # if thresh_hsv <= pixels_hsv[2] and (thresh <= pixels[0] and thresh <= pixels[1] and thresh <= pixels[2]):
                # if 1 <= pixels_hsv[2] <= 70 and j >data.shape[0]/2+10:

        #plotter(data_hsv_first) if debug_matplotlib else None
        #plotter(data_hsv) if debug_matplotlib else None

        # filter2 = ImageEnhance.Brightness(Image.fromarray(data_increased_brightness))
        # image_increased_brightness2 = filter2.enhance(1.5)
        # data_increased_brightness2 = np.asarray(image_increased_brightness2)
        #plotter(data_increased_brightness) if debug_matplotlib else None
        # plotter(data_increased_brightness2) if debug_matplotlib else None

        #plotter(data_mask) if debug_matplotlib else None
        # if file_name == "photon_in/u_arc_photonman_idleA_x2\\u_arc_photonman_idleA_x2_0399.bmp":
        #    plotter(data) if debug_matplotlib else None
        # plotter(data) if debug_matplotlib else None

        im2 = Image.fromarray(data_increased_brightness, mode="RGB")
        if dds:
            im2=Image.fromarray(data_increased_brightness, mode="RGBA")
            result_file = os.path.join(output_dir, os.path.basename(file_name))
            im2.save(result_file)
        else:
            im2 = Image.fromarray(data_increased_brightness, mode="RGB")

            result_file = os.path.join(output_dir, os.path.basename(file_name))
            im2.save(result_file)
            im3 = Image.fromarray(data_mask, mode="RGB")
            result_file = os.path.join(output_dir, os.path.basename(file_mask_name))
            im3.save(result_file)


