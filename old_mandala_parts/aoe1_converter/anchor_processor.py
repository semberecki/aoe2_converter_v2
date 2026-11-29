import os

from utils import get_file_input, chunks


def get_slx_data(input_slx_file):
    input_file_content = get_file_input(input_slx_file)
    header = input_file_content.pop(0)
    images_count = int(input_file_content.pop(0))

    images_chunks = list(chunks(input_file_content, 3))
    return {
        "header": header,
        "images_count": images_count,
        "images_chunks": images_chunks
    }


def get_anchoros_from_image_chunks(slx_data):
    images_chunks = slx_data["images_chunks"]
    anchor_coordineses_str = [chunk[0].split(",") for chunk in images_chunks]
    anchor_coordineses = [[int(chunk[0]), int(chunk[1])] for chunk in anchor_coordineses_str]
    return anchor_coordineses


def save_anchor(slx_data, calc_data, output_slx_file, is_temp=False, init_file=True, idx=None):
    #os.remove(output_slx_file)
    directory = os.path.dirname(output_slx_file)

    if not os.path.exists(directory):
        try:
            os.makedirs(directory)
            print(f"Directory created: {directory}")
        except Exception as e:
            print(f"Failed to create directory: {e}")
    else:
        print(f"Directory already exists: {directory}")


    if init_file:
        output_slx = open(output_slx_file, "w")
        output_slx.write(slx_data['header'] + "\n")
        output_slx.write(str(slx_data['images_count']) + "\n")
        init_file=False
    else:
        output_slx = open(output_slx_file, "a")

    anchor_type = 'new_anchor' if is_temp else 'scaled_new_anchor'
    if idx is None:
        for chunk, data in zip(slx_data['images_chunks'], calc_data):
            new_anchor = str(data[anchor_type][0]) + "," + str(data[anchor_type][1])
            output_slx.write(new_anchor + "\n")
            output_slx.write(chunk[1] + "\n")
            output_slx.write(chunk[2] + "\n")
    else:
        chunk = slx_data['images_chunks'][idx]
        data = calc_data[0]
        new_anchor = str(data[anchor_type][0]) + "," + str(data[anchor_type][1])
        output_slx.write(new_anchor + "\n")
        output_slx.write(chunk[1] + "\n")
        output_slx.write(chunk[2] + "\n")

    return init_file



def save_anchor_org(slx_data, output_slx_file):
    #os.remove(output_slx_file)
    output_slx = open(output_slx_file, "w")
    output_slx.write(slx_data['header'] + "\n")
    output_slx.write(str(slx_data['images_count']) + "\n")


    for chunk in slx_data['images_chunks']:
        output_slx.write(chunk[0] + "\n")
        output_slx.write(chunk[1] + "\n")
        output_slx.write(chunk[2] + "\n")