import os


def get_file_input(file_name):
    # Use a breakpoint in the code line below to debug your script.
    with open(file_name) as file:
        lines = [line.rstrip() for line in file]
        return lines


def chunks(lst, n):
    """Yield successive n-sized chunks from lst."""
    for i in range(0, len(lst), n):
        yield lst[i:i + n]

def chunks_with_filter(lst, n):
    """Yield successive n-sized chunks from lst."""
    new_lst = []
    filtered_list =[]
    for i in range(0, len(lst), n):
        new_lst.append(lst[i:i + n])
    for i in range(len(new_lst)):
        if i %2 ==0:
            filtered_list.extend(new_lst[i])
    return filtered_list

def get_pattern_images(input_array, pattern_array, offset, framerate):
    result_list = []
    for img in pattern_array:
        result_list.append(input_array[offset*framerate + (img-1)])
    return result_list

def process_data(pattern, input_file, output_file, add_last=False, aoe1=False, pattern2=None, input2=None, crop_last=False):
    input_file_content = get_file_input(input_file)
    header = input_file_content.pop(0)
    frame_number = int(input_file_content.pop(0))
    images_chunks = list(chunks(input_file_content, 3))

    images_chunks2=list()
    if input2:
        input_file_content = get_file_input(input2)
        input_file_content.pop(0)
        int(input_file_content.pop(0))
        images_chunks2 = list(chunks(input_file_content, 3))

    if not aoe1:
        input_frame_rate = int(frame_number / 16)
    else:
        input_frame_rate = int(frame_number / 32)

    result_images = list()

    if not aoe1:
        for i in range(16):
            result_images.extend(get_pattern_images(images_chunks, pattern, offset=i, framerate=input_frame_rate))
            if input2:
                result_images.extend(get_pattern_images(images_chunks2, pattern2, offset=i, framerate=input_frame_rate))

    else:
        for i in range(0, 32, 2):
            result_images.extend(get_pattern_images(images_chunks, pattern, offset=i, framerate=input_frame_rate))

    output_slx = open(output_file, "w")
    output_slx.write(header + "\n")
    if crop_last:
        result_images.pop()
    if add_last:
        output_slx.write(str(len(result_images) + 1) + "\n")
    elif frame_number % 10 == 1:
        output_slx.write(str(len(result_images) + 1) + "\n")
    else:
        output_slx.write(str(len(result_images)) + "\n")
    for idx, element in enumerate(result_images):
        output_slx.write(element[0] + "\n")
        output_slx.write(element[1] + "\n")
        output_slx.write(element[2] + "\n")
    if frame_number % 10 == 1:
        output_slx.write(images_chunks[-1][0] + "\n")
        output_slx.write(images_chunks[-1][1] + "\n")
        output_slx.write(images_chunks[-1][2] + "\n")
    if add_last:
        output_slx.write(images_chunks[0][0] + "\n")
        output_slx.write(images_chunks[0][1] + "\n")
        output_slx.write(images_chunks[0][2] + "\n")
    output_slx.close()


def generate_attack_pattern(object, pattern_nr, pattern_type='attack_pattern', crop_last=False):
    input_file = INPUT_DIR + object.input_file_attack
    pattern = getattr(object, pattern_type)[pattern_nr - 1]
    output_file = OUTPUT_DIR + object.output_file_attack[pattern_nr - 1]
    process_data(pattern, input_file, output_file, crop_last=crop_last)


def generate_idle_pattern(object, pattern_nr,  crop_last=False):
    input_file = INPUT_DIR + object.input_file_idle_b
    pattern = object.idle_pattern[pattern_nr - 1]
    output_file = OUTPUT_DIR + object.output_file_idle_b[pattern_nr - 1]
    process_data(pattern, input_file, output_file,  crop_last=crop_last)


# def generate_idle_pattern_versions(object, pattern_nr, input_name, output_name):
#     input_file = INPUT_DIR + input_name
#     pattern = object.idle_pattern[pattern_nr - 1]
#     output_file = OUTPUT_DIR + output_name
#     process_data(pattern, input_file, output_file)



INPUT_DIR="slx_input/"
INPUT_DIR_AOE1="aoe1_converter/aoe2_output/"
OUTPUT_DIR="aoe2_slx_output/"
OUTPUT_DIR_AOE1= "aoe1_slx_output/"
