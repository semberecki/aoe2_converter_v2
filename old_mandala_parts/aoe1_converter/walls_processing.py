import functools
from collections import namedtuple

import numpy as np

rgb_threshold = (255, 255,255)
shadow_color = np.array([229, 0, 229])

Point = namedtuple('Point', 'x y')
scale_factor = 2.0
trapeze_x_line = int(96 / scale_factor)
trapeze_y_line = int(48 / scale_factor)
shadow_color_mask = np.array([0, 0, 0])



def is_within_area(corner_coords, x, y, move_up_bottom=0, move_down_top=0,
                   line_x=trapeze_x_line, line_y=trapeze_y_line, use_top=False):
    pixel_coords = Point(x, y)
    line1 = Point(line_x, -line_y)
    line21 = Point(line_x, line_y)
    line23 =  Point(line_x, -line_y)
    line3 = Point(line_x, line_y)

    # s1 = get_sign(line1, corner_coords[1].x - 2, corner_coords[1].y, pixel_coords.x, pixel_coords.y + move_down_top)
    # s2 = get_sign(line21, corner_coords[2].x - 1, corner_coords[2].y - 1, pixel_coords.x, pixel_coords.y + move_down_top)
    s3 = get_sign(line23, corner_coords[2].x, corner_coords[2].y +3  , pixel_coords.x, pixel_coords.y + move_up_bottom)
    s4 = get_sign(line3, corner_coords[3].x - 1, corner_coords[3].y , pixel_coords.x, pixel_coords.y + move_up_bottom)

    if use_top:
        pass
        #cond = not s1 and not s2 and s3 and s4
    else:
        cond = s3 or s4

    if  cond:
        return True
    else:
        return False


def is_within_rectangle(x,y,line1_range, line2_range):
    if line1_range[0] <= x <= line2_range[0] and line1_range[1] <= y <= line2_range[1]:
        return True
    else:
        return False

def get_sign(v1, x2, y2, px, py, include_zero=True):
    v2 = (x2 - px, y2 - py)  # Vector 2
    xp = v1[0] * v2[1] - v1[1] * v2[0]  # Cross product
    if xp >= 0:
        return True
    else:
        return False

def check_if_on_line(v1, x2, y2, px, py, include_zero=True):
    v2 = (x2 - px, y2 - py)  # Vector 2
    xp = v1[0] * v2[1] - v1[1] * v2[0]  # Cross product
    if xp ==0:
        print(px, py)
        return True
    else:
        return False

def get_converter_points(anchor_coordines):
    p1 = Point(anchor_coordines[0] - trapeze_x_line, anchor_coordines[1])
    p2 = Point(anchor_coordines[0], anchor_coordines[1] - trapeze_y_line)
    p3 = Point(anchor_coordines[0] + trapeze_x_line, anchor_coordines[1])
    p4 = Point(anchor_coordines[0], anchor_coordines[1] + trapeze_y_line)
    return [p1, p2, p3, p4]

def get_shadow_points(offset_x=0, offset_y=0):
    p1 = Point(0, 0)
    p2 = Point(0, offset_y)
    p3 = Point(offset_x, 0)
    p4 = Point(offset_x, offset_y)
    return [p1, p2, p3, p4]



def get_object_indexes(corner_coords, data, move_up_bottom=0, move_down_top=0, shadow_size=40, use_shadow=False):
    is_within_line = functools.partial(is_within_area, move_up_bottom=trapeze_x_line,line_y=trapeze_y_line)

    def myfunc(r,g, b, y, x):
        c= r,g,b
        condition = c == (255,255, 255) or c == (0,255, 0)
        trapze_cond = is_within_line(corner_coords, x, y, move_up_bottom=move_up_bottom, move_down_top=move_down_top)
        if condition and trapze_cond:
        #if trapze_cond : # and trapze_cond:
            return True
        else:
            return False

    def myfunc_shadow(r, g, b, y, x):
        c = r, g, b
        condition =  c == (255, 0, 0)
        shadow_cond = is_within_rectangle(x, y, line1_range=(0, 0), line2_range=(data.shape[1], shadow_size))
        if condition and shadow_cond:
            return True
        else:
            return False


    y, x = np.meshgrid(np.arange(data.shape[0]), np.arange(data.shape[1]), indexing='ij')
    vfunc = np.vectorize(myfunc)
    vshadow = np.vectorize(myfunc_shadow)
    indexes = np.where(vfunc(data[:, :, 0], data[:, :, 1], data[:, :, 2], y, x))
    #data[indexes]=(0,0,0)
    return indexes


def get_shadow_indexes(data, shadow_size=40):
    def myfunc_shadow(r, g, b, y, x):
        c = r, g, b
        condition = c == (255, 0, 0)
        shadow_cond = is_within_rectangle(x, y, line1_range=(0, 0), line2_range=(data.shape[1], shadow_size))
        if condition and shadow_cond:
            return True
        else:
            return False

    y, x = np.meshgrid(np.arange(data.shape[0]), np.arange(data.shape[1]), indexing='ij')
    vshadow = np.vectorize(myfunc_shadow)
    shadow_indexes = np.where(vshadow(data[:, :, 0], data[:, :, 1], data[:, :, 2], y, x))
    return shadow_indexes

def get_line_indexes(data,corner_coords, line_x=trapeze_x_line, line_y=trapeze_y_line):
    p3 = Point(corner_coords[0] + trapeze_x_line, corner_coords[1])
    p4 = Point(corner_coords[0], corner_coords[1] + trapeze_y_line)

    line23 =  Point(line_x, -line_y)
    line3 = Point(line_x, line_y)

    s3 = get_sign(line23, corner_coords[2].x, corner_coords[2].y +3  , pixel_coords.x, pixel_coords.y + move_up_bottom)
    s4 = get_sign(line3, corner_coords[3].x - 1, corner_coords[3].y , pixel_coords.x, pixel_coords.y + move_up_bottom)


    def myfunc_line(r, g, b, y, x):
        c = r, g, b
        condition =  x * line_x == line_y
        if condition:
            return True
        else:
            return False

    y, x = np.meshgrid(np.arange(data.shape[0]), np.arange(data.shape[1]), indexing='ij')
    vshadow = np.vectorize(myfunc_line)
    line_indexes = np.where(vshadow(data[:, :, 0], data[:, :, 1], data[:, :, 2], y, x))
    return line_indexes


def apply_mask(data, data_mask):

    def myfunc(r,g, b, y, x):
        c= r,g,b
        condition = c == (255,0, 255)
        return condition


    y, x = np.meshgrid(np.arange(data_mask.shape[0]), np.arange(data_mask.shape[1]), indexing='ij')
    vfunc = np.vectorize(myfunc)
    indexes = np.where(vfunc(data_mask[:, :, 0], data_mask[:, :, 1], data_mask[:, :, 2], y, x))
    data[indexes]  = 255,0,255


def shift_indexes(data, indexes, shift_down=0, merge_shadow=False, mask_array=None):

    new_indexes = (indexes[0] + shift_down, indexes[1])
    arr =  data[indexes]
    if not merge_shadow:
        data[indexes]= (255,0,255)
    else:
        for i in range(len(indexes[0])):
            value=mask_array[indexes[0][i], indexes[1][i]]
            if tuple(value) != (255,0,0):
                data[indexes[0][i], indexes[1][i]]= (255,0,255)
            else:
                data[new_indexes] = arr  # slower

    #data[indexes]= (0,0,0)
    #data[new_indexes]= (0,0,0)

    if not merge_shadow:
        data[new_indexes] = arr  # slower
    # if not is_mask:
    #     data[indexes] = shadow_color # slower
    # else:
    #     data[indexes] = shadow_color_mask  #