import numpy as np

step_crop_pad = 1
step_pad_crop = 1


#
# step_crop_pad = 30
# step_pad_crop = 50


def perform_shift(new_data, op_type, axis):
    if op_type < 0:
        new_data = crop_and_pad(new_data, axis, step=abs(op_type))
    elif op_type > 0:
        new_data = pad_and_crop(new_data, axis, step=op_type)
    return new_data


def perform_inverse_shift(new_data, op_type, axis, scale):
    step = int(op_type * scale)
    if op_type < 0:
        new_data = pad_and_crop(new_data, axis, step=abs(step))
    elif op_type > 0:
        new_data = crop_and_pad(new_data, axis, step=step)
    return new_data


def crop_and_pad(img_array, axis, step=step_crop_pad):  # move left/up
    right = img_array.shape[1]
    bottom = img_array.shape[0]
    if axis == 0:
        left = step
        top = 0
    else:
        left = 0
        top = step

    image_arr_cropped = img_array[top:bottom, left:right]

    left_pad = 0
    top_pad = 0
    if axis == 0:
        right_pad = step
        bottom_pad = 0
    else:
        right_pad = 0
        bottom_pad = step

    return np.copy(
        np.pad(image_arr_cropped, ((top_pad, bottom_pad), (left_pad, right_pad), (0, 0)), mode='constant',
               constant_values=(
                   ((255, 0, 255), (255, 0, 255)), ((255, 0, 255), (255, 0, 255)), (0, 0))))


def pad_and_crop(img_array, axis, step=step_pad_crop):  # move right/down
    # plt.imshow(img_array)
    # plt.show()
    right_pad = 0
    bottom_pad = 0
    if axis == 0:
        left_pad = step
        top_pad = 0
    else:
        left_pad = 0
        top_pad = step

    img_padded = np.copy(
        np.pad(img_array, ((top_pad, bottom_pad), (left_pad, right_pad), (0, 0)), mode='constant',
               constant_values=(
                   ((255, 0, 255), (255, 0, 255)), ((255, 0, 255), (255, 0, 255)), (0, 0))))

    # plt.imshow(img_padded)
    # plt.show()

    if axis == 0:
        left = 0
        top = 0
        right = img_padded.shape[1] - step
        bottom = img_padded.shape[0]
        image_arr_cropped = img_padded[top:bottom, left:right]

    else:
        left = 0
        top = 0
        right = img_padded.shape[1]
        bottom = img_padded.shape[0] - step
        image_arr_cropped = img_padded[top:bottom, left:right]
        # plt.imshow(img_padded)
        # plt.show()
        # plt.imshow(image_arr_cropped)
        # plt.show()

    return image_arr_cropped


def pad_image_to_resolution(img, resolution):
    #  in case when you have odd number
    diff_x = resolution[1] - img.shape[1]
    diff_y = resolution[0] - img.shape[0]

    top_pad = np.floor((diff_y) / 2).astype(np.uint16)
    bottom_pad = np.ceil((diff_y) / 2).astype(np.uint16)
    right_pad = np.ceil((diff_x) / 2).astype(np.uint16)
    left_pad = np.floor((diff_x) / 2).astype(np.uint16)
    return np.copy(
        np.pad(img, ((top_pad, bottom_pad), (left_pad, right_pad), (0, 0)), mode='constant',
               constant_values=(
                   ((255, 0, 255), (255, 0, 255)), ((255, 0, 255), (255, 0, 255)), (0, 0))))


def crop_padding(img, resolution_padded, resolution_org, scale):
    diff_x = scale * (resolution_padded[1] - resolution_org[1])
    diff_y = scale * (resolution_padded[0] - resolution_org[0])

    top_pad = np.floor((diff_y) / 2).astype(np.uint16)
    bottom_pad = np.ceil((diff_y) / 2).astype(np.uint16)
    right_pad = np.ceil((diff_x) / 2).astype(np.uint16)
    left_pad = np.floor((diff_x) / 2).astype(np.uint16)

    top = top_pad
    left = left_pad
    right = img.shape[1] - right_pad
    bottom = img.shape[0] - bottom_pad

    image_arr_cropped = img[top:bottom, left:right]
    return image_arr_cropped


def pad_side(img, pad_value, x_padding=True):
    #  in case when you have odd number
    x_pad = [0,0]
    y_pad = [0,0]
    if x_padding:
        x_pad = pad_value
    else:
        y_pad = pad_value

    variables = ((255, 0, 255), (255, 0, 255)), ((255, 0, 255), (255, 0, 255)), (0, 0)
    return np.copy(
        np.pad(img, (y_pad, x_pad, (0, 0)), mode='constant',
               constant_values=(
                   np.asarray(variables, dtype="object"
               )))
    )

def pad_side_alpha(img, pad_x, pad_y):
    #  in case when you have odd number
    pad_value=(0,0,0,0)
    padded_array = np.copy(np.pad(
        img,
        pad_width=((pad_y[0], pad_y[1]), (pad_x[0], pad_x[1]), (0, 0)),
        mode='constant',
        constant_values= ((0, 0), (0, 0), (0, 0))
    ))

    return padded_array