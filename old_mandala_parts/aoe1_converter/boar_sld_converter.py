import glob
import os

import numpy as np
from PIL import Image

from aoe1_converter.anchor_processor import get_slx_data, get_anchoros_from_image_chunks, save_anchor_org, save_anchor
from aoe1_converter.boar import get_icon, get_processing_orders_boar, process_image_boar_list
from aoe1_converter.bushes_options import update_axis
from aoe1_converter.cropping_tools_expanded import pad_side, pad_and_crop, pad_side_alpha
from aoe1_converter.expand_image import plotter, expand_images_and_slx
from aoe1_converter.processing_calculators import round_proper
from aoe1_converter.units import SLX_DEBUG, IMAGES_DEBUG


def expand_images_and_slx_boar_sld(input_dir,
                               output_dir,
                               icon_path="", icon_height = 182, icon_scale=0.70,
                               use_alpha=True):

    slx_data = get_slx_data_from_sld_csv(input_dir)
    #save_anchor_org(slx_data,os.path.join(input_dir, slx_data['output_prefix']+".slx"  ))
    files_org = [filename for filename in glob.glob(input_dir + '/*.png') if filename[-5] != "d"]

    anchor_coordineses = get_anchoros_from_image_chunks(slx_data)

    icon, icon_mask, pig_data_alpha = get_icon(icon_path, icon_scale, use_alpha)
    calc_data = get_processing_orders_boar(files_org, anchor_coordineses, icon, icon_height)
    #save_anchor(slx_data, calc_data, os.path.join(output_dir, slx_data['output_prefix']+".slx" ))

    new_slx_data = get_new_slx_data(slx_data, calc_data)
    os.makedirs(output_dir, exist_ok=True)
    set_sld_to_csv(new_slx_data,output_dir)


    process_image_boar_list_with_alpha(files_org, output_dir, calc_data, icon, pig_data_alpha)





def get_slx_data_from_sld_csv(input_csv_dir):
    pattern = os.path.join(input_csv_dir, "*.png.csv")
    file_list = glob.glob(pattern)

    header = "SLX 0.5"
    images_count = len(file_list)

    anchors = list()
    for path in file_list:

        with open(path, 'r') as f:
            first_line = f.readline().strip()  # remove any trailing newline
            anchors.append(first_line)

    image_name_list = [os.path.basename(f)[:-4] for f in file_list]
    image_mask_list = [os.path.basename(f)[:-8]+"d.png" for f in file_list]
    images_chunks = list(zip(anchors, image_mask_list, image_name_list))
    return {
        "header": header,
        "images_count": images_count,
        "images_chunks": images_chunks,
        "output_prefix": os.path.basename(file_list[0])[:-12]
    }

def get_new_slx_data(slx_data , calc_data):


    new_slx_data =  {
        "header": slx_data["header"],
        "images_count": slx_data['images_count'],
        "images_chunks": [],
    }
    #os.remove(output_slx_file)
    for chunk, data in zip(slx_data['images_chunks'], calc_data):
        new_anchor = str(data["scaled_new_anchor"][0]) + "," + str(data["scaled_new_anchor"][1])
        new_slx_data["images_chunks"].append((new_anchor, chunk[1], chunk[2]))

    return new_slx_data


def set_sld_to_csv(slx_data, output_csv_dir):

    for chunk in slx_data['images_chunks']:
        out = os.path.join(output_csv_dir, chunk[2]) + ".csv"
        with open(out, "w") as file:
            file.write(chunk[0])




def process_image_boar_list_with_alpha(file_paths, output_dir, calc_data, icon, pig_data_alpha,
                            debug_matplotlib=False, input_indexes_list=None):
    idx =0

    for filename, trans_data in zip(file_paths, calc_data):
        im_loaded = Image.open(filename)
        data = np.asarray(im_loaded)
        #set_shadow(corner_coords, data)  # for testing
        #print(filename)

        data = pad_side_alpha(data, trans_data['resolution_pad_x'], trans_data['resolution_pad_y'])

        #plotter(data)
        plotter(data) if debug_matplotlib else None


        image_half = round_proper(icon.shape[1] / 2)
        icon_start = trans_data['scaled_new_anchor'][0] - image_half
        icon_end =  trans_data['scaled_new_anchor'][0] + image_half
        print(icon_start)
        paste= True
        if paste:
            data_image = Image.fromarray(data, mode="RGBA")
            # #res = np.concatenate((icon, pig_data_alpha), axis=2)
            #pig_data_alpha_squeeze = pig_data_alpha.squeeze()
            icon_image = Image.fromarray(icon)
            data_image.paste(icon_image, (icon_start, 0)) #, Image.fromarray(pig_data_alpha_squeeze))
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