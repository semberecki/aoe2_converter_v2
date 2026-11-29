import math

import numpy as np
from PIL import Image, ImageDraw, ImageChops

from aoe1_converter.processing_calculators import round_proper


## Unused but very precise way to calculate ellipse arc lengh
def calc_elipse(a, b, T0, T1):
    from numpy import pi, sin, cos
    from scipy.special import ellipeinc
    from scipy.integrate import quad

    def arclength(T0, T1, a, b):
        m = 1 - (b / a) ** 2
        t1 = ellipeinc(T1 - 0.5 * pi, m)
        t0 = ellipeinc(T0 - 0.5 * pi, m)
        return a * (t1 - t0)

    def numerical_length(T0, T1, a, b):
        f = lambda t: (a ** 2 * sin(t) ** 2 + b ** 2 * cos(t) ** 2) ** 0.5
        return quad(f, T0, T1)

    y, err = numerical_length(T0, T1, a, b)
    ell = arclength(T0, T1, a, b)
    # assert (abs(ell - y) < 1e-12)
    return ell, abs(ell - y)


def get_ellipse_circumference(angles, shape, step=0.1):
    a = (shape[2] - shape[0]) / 2
    b = (shape[3] - shape[1]) / 2

    angle = angles[0]
    x0 = a * math.cos(math.radians(angle))
    y0 = b * math.sin(math.radians(angle))
    d = 0
    while (angle <= angles[1] + step):
        x = a * math.cos(math.radians(angle))
        y = b * math.sin(math.radians(angle))
        d += distance(x0, y0, x, y)
        x0 = x
        y0 = y
        angle += step

    # print("Circumference of ellipse = %f" % d)
    return d
def get_pairs_and_dist_list(a, b, angle_step, angles):
    all_values = np.arange(angles[0], angles[1] + angle_step, angle_step)
    all_pairs = list(zip(all_values, all_values[1:]))
    dist_list = []
    for angle1, angle2 in all_pairs:
        x0 = a * math.cos(math.radians(angle1))
        y0 = b * math.sin(math.radians(angle1))
        x1 = a * math.cos(math.radians(angle2))
        y1 = b * math.sin(math.radians(angle2))
        dist_list.append(distance(x0, y0, x1, y1))
    # precise arc len calc
    #         rad = 2 * math.pi / 360
    #         arc_len, err = calc_elipse(a, b, rad*x, rad*(x+1))
    return all_pairs, dist_list


SEGMENT_LENGTH=15
def draw_ellipse_perspective(draw, shape, tile_border, segment_len=11, color="black", freq=1, dotted=False, draw_lines=True):
    shape_a = shape[0]
    shape_b = shape[1]
    shape_c = shape[2]
    shape_d = shape[3]

    sec_color = color
    #sec_color = "yellow"

    ellipse_circumference_a = get_ellipse_circumference((-45, 45), shape_a)
    ellipse_circumference_b = get_ellipse_circumference((45, 135), shape_b)
    ellipse_circumference_c = get_ellipse_circumference((135, 225), shape_c)
    ellipse_circumference_d = get_ellipse_circumference((225, 315), shape_d)


    line1 = get_line_lenght(True, tile_border[0][0:2])
    line2 = get_line_lenght(True, tile_border[1][1:3])
    line3 = get_line_lenght(True,  tile_border[2][2:4])
    tile_border_north = [tile_border[3][0], tile_border[3][3]]
    line4 = get_line_lenght(False, tile_border_north)

    total_length = ellipse_circumference_a + ellipse_circumference_b +ellipse_circumference_c +ellipse_circumference_d+ \
                   line1[0] + line2[0] + line3[0] + line4[0]

    global SEGMENT_LENGTH
    # SEGMENT_LENGTH= 27
    #SEGMENT_LENGTH= 14
    SEGMENT_LENGTH= segment_len
    last_dist, do_draw = draw_doted_arc(draw, shape_a, (-45, 45), ellipse_circumference_a,
                                        color=color, freq=freq)
    if draw_lines:
        last_dist, do_draw = draw_dotted_line(draw, tile_border[0][0:2],line1, color=sec_color, dotted=dotted,
                                          last_dist=last_dist, was_do_draw=do_draw)


    last_dist, do_draw = draw_doted_arc(draw, shape_d, (45, 135),   ellipse_circumference_b,
                                        color=color, freq=freq,
                                         last_dist=last_dist, was_do_draw=do_draw)
    if draw_lines:
        last_dist, do_draw = draw_dotted_line(draw, tile_border[1][1:3], line2, color=sec_color, dotted=dotted,
                     last_dist=last_dist, was_do_draw=do_draw)


    last_dist, do_draw = draw_doted_arc(draw, shape_c, (135, 225), ellipse_circumference_c,
                                        color=color, freq=freq,
                                        last_dist=last_dist, was_do_draw=do_draw)
    if draw_lines:
        last_dist, do_draw =  draw_dotted_line(draw, tile_border[2][2:4], line3, color=sec_color, dotted=dotted,
                     last_dist=last_dist, was_do_draw=do_draw)


    last_dist, do_draw = draw_doted_arc(draw, shape_b, (225, 315), ellipse_circumference_d,
                                        color=color, freq=freq,
                                        last_dist=last_dist, was_do_draw=do_draw)

    if draw_lines:
        draw_dotted_line(draw, tile_border_north,  line4, color=sec_color,dotted=dotted,
                     last_dist=last_dist, was_do_draw=do_draw)


def draw_ellipse_perspective_conditional(draw, shape, tile_border, segment_len=11, color="black", freq=1, dotted=False,
                              draw_lines=True):
    shape_a = shape[0]
    shape_b = shape[1]
    shape_c = shape[2]
    shape_d = shape[3]

    sec_color = color

    #sec_color = "yellow"

    ellipse_circumference_a = get_ellipse_circumference((-45, 45), shape_a)
    ellipse_circumference_b = get_ellipse_circumference((45, 135), shape_b)
    ellipse_circumference_c = get_ellipse_circumference((135, 225), shape_c)
    ellipse_circumference_d = get_ellipse_circumference((225, 315), shape_d)


    line1 = get_line_lenght(True, tile_border[0][0:2])
    line2 = get_line_lenght(True, tile_border[1][1:3])
    line3 = get_line_lenght(True,  tile_border[2][2:4])
    tile_border_north = [tile_border[3][0], tile_border[3][3]]
    line4 = get_line_lenght(False, tile_border_north)

    total_length = ellipse_circumference_a + ellipse_circumference_b +ellipse_circumference_c +ellipse_circumference_d+ \
                   line1[0] + line2[0] + line3[0] + line4[0]

    global SEGMENT_LENGTH
    # SEGMENT_LENGTH= 27
    #SEGMENT_LENGTH= 14
    SEGMENT_LENGTH= segment_len
    last_dist, do_draw = draw_doted_arc_conditional(draw, shape_a, (-45, 45), ellipse_circumference_a,
                                        color=color, freq=freq)
    #not needed for chicken
    if draw_lines:
        last_dist, do_draw = draw_dotted_line(draw, tile_border[0][0:2],line1, color=sec_color, dotted=dotted,
                                          last_dist=last_dist, was_do_draw=do_draw)


    last_dist, do_draw = draw_doted_arc_conditional(draw, shape_d, (45, 136),   ellipse_circumference_b,
                                        color=color, freq=freq,
                                         last_dist=last_dist, was_do_draw=do_draw)
    if draw_lines:
        last_dist, do_draw = draw_dotted_line(draw, tile_border[1][1:3], line2, color=sec_color, dotted=dotted,
                     last_dist=last_dist, was_do_draw=do_draw, off_x=0)


    last_dist, do_draw = draw_doted_arc_conditional(draw, shape_c, (134, 225), ellipse_circumference_c,
                                        color=color, freq=freq,
                                        last_dist=last_dist, was_do_draw=do_draw)
    if draw_lines:
        last_dist, do_draw =  draw_dotted_line(draw, tile_border[2][2:4], line3, color=sec_color, dotted=dotted,
                     last_dist=last_dist, was_do_draw=do_draw)


    last_dist, do_draw = draw_doted_arc_conditional(draw, shape_b, (225, 315), ellipse_circumference_d,
                                        color=color, freq=freq,
                                        last_dist=last_dist, was_do_draw=do_draw)

    if draw_lines:
        draw_dotted_line(draw, tile_border_north,  line4, color=sec_color,dotted=dotted,
                     last_dist=last_dist, was_do_draw=do_draw)



def draw_dotted_line(draw, tile_border, line_params,color="black", dotted=False,
                     last_dist=0, was_do_draw=True,  off_x=0, off_y=0, ):
    if not dotted:
        draw.line(tile_border, fill=color, width=4)
        return None, None

    lenght, a, ux, uy = line_params

    do_draw = was_do_draw

    start_length = 0
    end_length=round_proper(SEGMENT_LENGTH - last_dist)
    length_int = round_proper(lenght)

    inc=0

    pairs_list = []
    first_run=True
    seg_size=0
    #("start")
    while inc != end_length or first_run:
        first_run=False
        seg_size = end_length - inc
        pairs_list.append((inc, end_length))
        if do_draw:
            lines = [
                round_proper(a[0] + ux * inc) + off_x,
                round_proper(a[1] + uy * inc) + off_y,
                round_proper(a[0] + ux * end_length) + off_x,
                round_proper(a[1] + uy * end_length) + off_y
            ]
            #print(lines)
            draw.line(lines, fill=color, width=4)
            do_draw = False
        else:
            do_draw = True

        inc+=(end_length-inc)

        lenght_diff = length_int-end_length
        if lenght_diff > SEGMENT_LENGTH:
            end_length+=SEGMENT_LENGTH
        else:
            end_length+=lenght_diff
    a=2
    #for step in range(start, round_proper(lenght), SEGMENT_LENGTH):
    if seg_size > SEGMENT_LENGTH:
        assert False
    if seg_size == SEGMENT_LENGTH:
        seg_size=0
        do_draw = not do_draw

    return seg_size, not do_draw


def get_line_lenght(invert, tile_border):
    if invert:
        b, a = tile_border
    else:
        a, b = tile_border
    diff_x = (b[0] - a[0])
    diff_y = (b[1] - a[1])
    lenght = math.sqrt(diff_x ** 2 + diff_y ** 2)
    ux, uy = diff_x / lenght, diff_y / lenght

    return lenght, a, ux, uy


def distance(x1, y1, x2, y2):
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)


def draw_doted_arc_conditional(draw, shape2b, angles,ellipse_circumference, color="black", freq=1, last_dist=0,
                   was_do_draw=True):
    # return
    if freq == 1:
        # 1) Extract alpha channel
        base = draw._image
        w, h = base.size
        alpha = base.split()[3]  # "A" channel as 8-bit image

        # 2) Make mask where alpha == 0
        #    Using point() to efficiently convert transparency to mask
        transparent_mask = alpha.point(lambda a: 255 if a < 100 else 0)
        arc_mask = Image.new("L", (w, h), 0)
        draw_arc_mask = ImageDraw.Draw(arc_mask)
        draw_arc_mask.arc(shape2b, start=angles[0], end=angles[1], fill=255, width=3)

        # 4) Combine: arc AND transparent areas
        final_mask = ImageChops.multiply(arc_mask, transparent_mask)

        # 5) Create an image containing the arc color
        arc_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        draw_arc_color = ImageDraw.Draw(arc_img)
        draw_arc_color.arc(shape2b, start=angles[0], end=angles[1], fill=color, width=3)

        result = Image.composite(arc_img, draw._image, final_mask)
        draw._image.paste(result)
        return None, None




def draw_doted_arc(draw, shape2b, angles,ellipse_circumference, color="black", freq=1, last_dist=0,
                   was_do_draw=True):
    # return
    if freq == 1:
        draw.arc(shape2b, start=angles[0], end=angles[1], fill=color, width=3)
        return None, None
        # for x in range(*angles):
        #     if (x % freq) == 0:
        #       draw.arc(shape2b, start=x, end=x + 1, fill=color, width=4)

    a = (shape2b[2] - shape2b[0]) / 2
    b = (shape2b[3] - shape2b[1]) / 2


    angle_step = 0.1
    # split_number = 90
    # onetenth = ellipse_circumference / split_number
    # print(onetenth)
    onetenth = SEGMENT_LENGTH  ## fixed
    split_number = round_proper(ellipse_circumference / onetenth) # TODO is -1 needed

    all_pairs, dist_list = get_pairs_and_dist_list(a, b, angle_step, angles) # TODO optimization

    pairs_iterator = 0
    last_dist_temp = 0
    combined_dist_list = []
    xangle_list = [all_pairs[0][0]]
    if_first = True
    # was_break = False
    #start_angle = xangle = math.degrees(atan2(y, x))

    for i in range(split_number):
        if if_first:
            dist = last_dist
            if_first = False
        else:
            dist = 0

        if pairs_iterator == len(all_pairs):
            break

        while (dist < onetenth):
            if pairs_iterator == len(all_pairs):
                angle = all_pairs[pairs_iterator-1][1]
                break
            dist += dist_list[pairs_iterator]
            last_dist_temp = dist
            angle = all_pairs[pairs_iterator][1]
            pairs_iterator += 1

        combined_dist_list.append(last_dist_temp)
        xangle_list.append(angle)

    #xangle_list.append(xangle_list[-1]+0.3)

    do_draw = was_do_draw
    for x, y in zip(xangle_list, xangle_list[1:]):
        if do_draw:
            draw.arc(shape2b, start=x, end=y, fill=color, width=4)
            do_draw = False
        else:
            do_draw = True

    return last_dist_temp, not do_draw

