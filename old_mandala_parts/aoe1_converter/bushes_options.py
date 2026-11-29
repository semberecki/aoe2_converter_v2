import itertools
import time
from collections import namedtuple

import numpy as np
from aoe1_converter.expand_image import plotter

shadow_color = np.array([229, 0, 229])
shadow_color = np.array([180, 0, 180])

shadow_color_mask = np.array([255, 0, 0])
rgb_threshold = (220, 0,220)
rgb_threshold = (180, 0,180)
#shadow_color =  np.array([100, 100, 100])

rgb_threshold = (166, 0,166)
shadow_color = np.array([166, 0, 166])
shadow_color = np.array([180, 0, 180])
shadow_color = np.array([210, 0, 210])
shadow_color = np.array([229, 0, 229])


runtime_avg = [0, 0,0,0,0]
def set_shadow(corner_coords, data):
    global runtime_avg
    option1_data = data.copy()
    start1 = time.time()
    option1_loop(corner_coords, option1_data)
    end1 = time.time()
    print("option1 ", end1 - start1)
    runtime_avg[0] +=  end1 - start1
    # plotter(option1_data)

    option2_data = data.copy()
    start2 = time.time()
    option2_vectorize(corner_coords, option2_data)
    end2 = time.time()
    print("option2 ", end2 - start2)
    runtime_avg[1] +=  end2 - start2

    # plotter(option2_data)

    option3_data = data.copy()
    start3 = time.time()
    option3_filter(corner_coords, option3_data)
    end3 = time.time()
    print("option3 ", end3 - start3)
    runtime_avg[2] +=  end3 - start3

    # plotter(option3_data)

    option4_data = data.copy()
    start4 = time.time()
    option4_where(corner_coords, option4_data)
    end4 = time.time()
    print("option4 ", end4 - start4)
    runtime_avg[3] +=  end4 - start4

    # plotter(option4_data)

    option5_data = data.copy()
    start5 = time.time()
    option5_bolean_indexing(corner_coords, option5_data)
    end5 = time.time()
    print("option5 ", end5 - start5)
    runtime_avg[4] +=  end5 - start5

    #plotter(option5_data)
    print()


Point = namedtuple('Point', 'x y')
offset_x = 96
offset_y = 48


def get_cornver_points(anchor_coordines):
    p1 = Point(anchor_coordines[0] - offset_x, anchor_coordines[1])
    p2 = Point(anchor_coordines[0], anchor_coordines[1] - offset_y)
    p3 = Point(anchor_coordines[0] + offset_x, anchor_coordines[1])
    p4 = Point(anchor_coordines[0], anchor_coordines[1] + offset_y)
    return [p1, p2, p3, p4]

def update_axis(corner_coords, value, axis=0):
    new_corner_coords = list()
    for point in corner_coords:
        new_point = [point[0], point[1]]
        new_point[axis] += value
        new_corner_coords.append(Point(new_point[0], new_point[1]))
    return new_corner_coords

def get_line_params(corner_coords, x, y):
    pixel_coords = Point(x, y)
    # line1 = Point(corner_coords[1].x - corner_coords[0].x, corner_coords[1].y - corner_coords[0].y)
    # line21 = Point(corner_coords[2].x - corner_coords[1].x, corner_coords[2].y - corner_coords[1].y)
    # line23 = Point(corner_coords[2].x - corner_coords[3].x, corner_coords[2].y - corner_coords[3].y)
    # line3 = Point(corner_coords[3].x - corner_coords[0].x, corner_coords[3].y - corner_coords[0].y)
    line1 = Point(offset_x, -offset_y)
    line21 = Point(offset_x, offset_y)
    line23 = line1
    line3 = line21
    s1 = get_sign(line1, corner_coords[1].x - 2, corner_coords[1].y, pixel_coords.x, pixel_coords.y)
    s2 = get_sign(line21, corner_coords[2].x - 1, corner_coords[2].y - 1, pixel_coords.x, pixel_coords.y)
    s3 = get_sign(line23, corner_coords[2].x, corner_coords[2].y - 1, pixel_coords.x, pixel_coords.y)
    s4 = get_sign(line3, corner_coords[3].x - 1, corner_coords[3].y - 1, pixel_coords.x, pixel_coords.y)

    if not s1 and not s2 and s3 and s4:
        return True
    else:
        return False

def get_line_params2(corner_coords, x, y):
    pixel_coords = Point(x, y)
    # line1 = Point(corner_coords[1].x - corner_coords[0].x, corner_coords[1].y - corner_coords[0].y)
    # line21 = Point(corner_coords[2].x - corner_coords[1].x, corner_coords[2].y - corner_coords[1].y)
    # line23 = Point(corner_coords[2].x - corner_coords[3].x, corner_coords[2].y - corner_coords[3].y)
    # line3 = Point(corner_coords[3].x - corner_coords[0].x, corner_coords[3].y - corner_coords[0].y)
    line1 = Point(offset_x, -offset_y)
    line21 = Point(offset_x, offset_y)
    line23 = line1
    line3 = line21
    s1 = get_sign(line1, corner_coords[1].x - 2, corner_coords[1].y, pixel_coords.x, pixel_coords.y)
    s2 = get_sign(line21, corner_coords[2].x - 1, corner_coords[2].y - 1, pixel_coords.x, pixel_coords.y)
    s3 = get_sign(line23, corner_coords[2].x, corner_coords[2].y - 1, pixel_coords.x, pixel_coords.y)
    s4 = get_sign(line3, corner_coords[3].x - 1, corner_coords[3].y - 1, pixel_coords.x, pixel_coords.y)

    if s1 and s2 and s3 and s4:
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

# i moved it to mandala_options2
def get_line_params_farms(corner_coords, x, y):
    pixel_coords = Point(x, y)
    # line1 = Point(corner_coords[1].x - corner_coords[0].x, corner_coords[1].y - corner_coords[0].y)
    # line21 = Point(corner_coords[2].x - corner_coords[1].x, corner_coords[2].y - corner_coords[1].y)
    # line23 = Point(corner_coords[2].x - corner_coords[3].x, corner_coords[2].y - corner_coords[3].y)
    # line3 = Point(corner_coords[3].x - corner_coords[0].x, corner_coords[3].y - corner_coords[0].y)
    line1 = Point(offset_x, -offset_y)
    line21 = Point(offset_x, offset_y)
    line23 = line1
    line3 = line21
    s1 = get_sign_line(line1, corner_coords[1].x - 2, corner_coords[1].y, pixel_coords.x, pixel_coords.y)
    s2 = get_sign_line(line21, corner_coords[2].x - 1, corner_coords[2].y - 1, pixel_coords.x, pixel_coords.y)
    s3 = get_sign_line(line23, corner_coords[2].x, corner_coords[2].y - 1, pixel_coords.x, pixel_coords.y)
    s4 = get_sign_line(line3, corner_coords[3].x - 1, corner_coords[3].y - 1, pixel_coords.x, pixel_coords.y)

    if not s1 and not s2 and s3 and s4:
        return True
    else:
        return False



def get_sign_line(v1, x2, y2, px, py, include_zero=True):
    v2 = (x2 - px, y2 - py)  # Vector 2
    xp = v1[0] * v2[1] - v1[1] * v2[0]  # Cross product
    if xp >= 100:
        return True
    else:
        return False

def option5_bolean_indexing(corner_coords, data):
    def myfunc(r, b, y, x):
        if get_line_params(corner_coords, x, y) and r > 220 and b > 220:
            return True
        else:
            return False

    y, x = np.meshgrid(np.arange(data.shape[0]), np.arange(data.shape[1]), indexing='ij')
    vfunc = np.vectorize(myfunc)
    indexes = vfunc(data[:, :, 0], data[:, :, 2], y, x)
    data[indexes] = shadow_color
    #np.putmask(data,  indexes, shadow_color) # needs data and indexes have the same dim

def option5_where(corner_coords, data, is_mask=False, indexes=None):
    def myfunc(r,g, b, y, x):
        if not is_mask:
            condition  = r > rgb_threshold[0] and b > rgb_threshold[2]
        else:
            condition = r == 255 and g == 0 and b == 255

        if get_line_params(corner_coords, x, y) and condition:
            return True
        else:
            return False
    if indexes is None:
        y, x = np.meshgrid(np.arange(data.shape[0]), np.arange(data.shape[1]), indexing='ij')
        vfunc = np.vectorize(myfunc)
        indexes = np.where(vfunc(data[:, :, 0], data[:, :, 1], data[:, :, 2], y, x))
    if not is_mask:
        data[indexes] = shadow_color # slower
    else:
        data[indexes] = shadow_color_mask  #
    return indexes
    #data[indexes[0], indexes[1]] = shadow_color

def option4_where(corner_coords, data, is_mask=False):
    def myfunc(r,g, b, y, x):
        if not is_mask:
            condition  = r > rgb_threshold[0] and b > rgb_threshold[2]
        else:
            condition = r == 255 and g == 0 and b == 255

        if get_line_params(corner_coords, x, y) and condition:
            return True
        else:
            return False

    y, x = np.meshgrid(np.arange(data.shape[0]), np.arange(data.shape[1]), indexing='ij')
    vfunc = np.vectorize(myfunc)
    indexes = np.where(vfunc(data[:, :, 0], data[:, :, 1], data[:, :, 2], y, x))
    if not is_mask:
        data[indexes] = shadow_color # slower
    else:
        data[indexes] = shadow_color_mask  #
    #data[indexes[0], indexes[1]] = shadow_color


def option3_filter(corner_coords, data):
    grid = list(itertools.product(range(0, data.shape[1]), range(0, data.shape[0])))
    pairs = list(filter(lambda x: get_line_params(corner_coords, x[0], x[1]) and data[x[1], x[0], 0] > 199 and data[
        x[1], x[0], 2] > 199, grid))
    # pairs = list(filter(lambda x: get_line_params(corner_coords,x[0], x[1]) and data[x[1], x[0],0] > 199 and data[x[1], x[0],2] > 199,  x, y))
    pairs_array = np.array(pairs)
    data[pairs_array[:, 1], pairs_array[:, 0]] = shadow_color


def option2_vectorize(corner_coords, data):
    y, x = np.meshgrid(np.arange(data.shape[0]), np.arange(data.shape[1]), indexing='ij')

    def myfunc(r, g, b, y, x):
        "Return a-b if a>b, otherwise return a+b"
        if get_line_params(corner_coords, x, y) and r > 199 and b > 199:
            # return shadow_color[0], shadow_color[1], shadow_color[2]
            return 100, 100, 100
        else:
            return r, g, b

    vfunc = np.vectorize(myfunc)
    data[:] = np.moveaxis(np.stack(vfunc(data[:, :, 0], data[:, :, 1], data[:, :, 2], y, x)), 0, -1)


def option1_loop(corner_coords, data):
    h = data.shape[0]
    w = data.shape[1]
    # loop over the image, pixel by pixel
    for y in range(0, h):
        for x in range(0, w):
            if get_line_params(corner_coords, x, y):
                if data[y, x, 0] > 199 and data[y, x, 2] > 199:
                    # data[y, x] = np.array([229,0,229])
                    data[y, x] = shadow_color  # left for debug

# too slow due 3times more element overlook
# def myfunc2(inp_data, y, x):
#     "Return a-b if a>b, otherwise return a+b"
#     if get_line_params(corner_coords, x, y) and data[y, x, 0] > 199 and data[y, x, 2] > 199:
#         return True
#     else:
#         return False
#
# vfunc2 = np.vectorize(myfunc2)
# y2, x2,z2 = np.meshgrid(np.arange(data.shape[0]), np.arange(data.shape[1]), np.arange(data.shape[2]), indexing='ij')
# indexes = np.where(vfunc2(data, y2, x2))

# fn = functools.partial(get_line_params, corner_coords) # to slow
