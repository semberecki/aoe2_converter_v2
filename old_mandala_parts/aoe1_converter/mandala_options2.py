import math
from collections import namedtuple

import numpy as np

from aoe1_converter.mandala_options import shadow_color
from aoe1_converter.processing_calculators import round_proper

Point = namedtuple('Point', 'x y')

shadow_color = np.array([0, 0, 0]) # changed to totally black
shadow_color_mask = np.array([255, 0, 0])
rgb_threshold = (180, 0,180) # was used for tc
rgb_threshold = (220, 0,220)

class Diamond():
    def __init__(self,  tiles=7, off=0, do_center_offset=True):
        self.tiles=tiles


        if do_center_offset:
            self.offset_x = (96*(tiles)*2 + 96) + off
            self.offset_y = (48*(tiles)*2 + 48) + off
        else:
            self.offset_x = (96*(tiles)*2) + off
            self.offset_y = (48*(tiles)*2) + off
        print("offsets: ", self.offset_x, self.offset_y)
        self.do_center_offset = do_center_offset

        #9 - 5 t
        #7 - 4 t
        #5 - 3 t
        #3 - 2 t
        #1 - 1 t

    def get_cornver_points(self, anchor_coordines):
        p1 = Point(anchor_coordines[0] - self.offset_x, anchor_coordines[1])
        p2 = Point(anchor_coordines[0], anchor_coordines[1] -  self.offset_y)
        p3 = Point(anchor_coordines[0] +  self.offset_x, anchor_coordines[1])
        p4 = Point(anchor_coordines[0], anchor_coordines[1] +  self.offset_y)
        return [p1, p2, p3, p4]


    def get_cornver_points_ellipse(self, anchor_coordines):
        width=4
        if self.do_center_offset:
            off_x = 96
            off_y = 48
        else:
            off_x = 0
            off_y = 0
        a = round_proper(192 * self.tiles / math.sqrt(2))+off_x + width
        b = round_proper(96 * self.tiles / math.sqrt(2))+off_y +width
        p1 = Point(anchor_coordines[0] - a, anchor_coordines[1])
        p2 = Point(anchor_coordines[0], anchor_coordines[1] -  b)
        p3 = Point(anchor_coordines[0] +  a, anchor_coordines[1])
        p4 = Point(anchor_coordines[0], anchor_coordines[1] + b)
        return [p1, p2, p3, p4]

    @staticmethod
    def get_cornver_points_to_tuple(points, inverted=False):
        p1 = points[0]
        p2 = points[1]
        p3 = points[2]
        p4 = points[3]
        if inverted:
            return [(p1.y, p1.x), (p2.y, p2.x), (p3.y, p3.x), (p4.y, p4.x)]

        else:
            return [(p1.x, p1.y), (p2.x, p2.y), (p3.x, p3.y), (p4.x, p4.y)]
    @staticmethod
    def update_axis(corner_coords, value, axis=0):
        new_corner_coords = list()
        for point in corner_coords:
            new_point = [point[0], point[1]]
            new_point[axis] += value
            new_corner_coords.append(Point(new_point[0], new_point[1]))
        return new_corner_coords

    @staticmethod
    def get_shape(trans_data, offset_x=96, offset_y=0, tiles=7):
        # a = 5 * 96 * math.sqrt(2)
        # b = 5 * 96
        # a = 960 - 5
        # b = 480 - 5

        a = 192 * tiles / math.sqrt(2)
        b = 96 * tiles / math.sqrt(2)
        shape2b = [
            trans_data['scaled_new_anchor'][0] - a + offset_x,
            trans_data['scaled_new_anchor'][1] - b + offset_y,
            trans_data['scaled_new_anchor'][0] + a + offset_x,
            trans_data['scaled_new_anchor'][1] + b + offset_y,

        ]
        return shape2b

    def get_ellipse_shape(self, trans_data, small_offset = 1):
        if self.do_center_offset:
            shape7a = self.get_shape(trans_data, offset_x=96 + small_offset, offset_y=small_offset, tiles=self.tiles)
            shape7b = self.get_shape(trans_data, offset_x=0, offset_y=-48, tiles=self.tiles)
            shape7c = self.get_shape(trans_data, offset_x=-96, offset_y=0, tiles=self.tiles)
            shape7d = self.get_shape(trans_data, offset_x=small_offset, offset_y=48 + small_offset, tiles=self.tiles)
        else:
            shape7a = self.get_shape(trans_data, offset_x=small_offset, offset_y=small_offset, tiles=self.tiles)
            shape7b = self.get_shape(trans_data, offset_x=0, offset_y=0, tiles=self.tiles)
            shape7c = self.get_shape(trans_data, offset_x=0, offset_y=0, tiles=self.tiles)
            shape7d = self.get_shape(trans_data, offset_x=small_offset, offset_y=small_offset, tiles=self.tiles)
        return [shape7a, shape7b, shape7c, shape7d]

    ### this is used for farms
    def get_line_params(self, corner_coords, x, y):
        pixel_coords = Point(x, y)
        if pixel_coords.x <= corner_coords[0].x:
            return False
        if pixel_coords.y < corner_coords[1].y:
            return False
        if pixel_coords.x >= corner_coords[2].x:
            return False
        if pixel_coords.y >= corner_coords[3].y:
            return False

        line1 = Point(self.offset_x, -self.offset_y)
        line21 = Point(self.offset_x, self.offset_y)
        line23 = line1
        line3 = line21
        s1, d1 = self.get_sign(line1, corner_coords[1].x - 2, corner_coords[1].y, pixel_coords.x, pixel_coords.y,
                           negation=True)
        s2, d2 = self.get_sign(line21, corner_coords[2].x - 1, corner_coords[2].y - 1, pixel_coords.x, pixel_coords.y,
                           negation=True)
        s3, d3 = self.get_sign(line23, corner_coords[2].x, corner_coords[2].y - 1, pixel_coords.x, pixel_coords.y)
        s4, d4 = self.get_sign(line3, corner_coords[3].x - 1, corner_coords[3].y - 1, pixel_coords.x, pixel_coords.y)

        thickness = 6
        if s1 and s2 and s3 and s4: # negation included:
        # if not( s1 and not (s2 and s3 and s4) or \
        #     s2 and not (s1 and s3 and s4) or \
        #     s3 and not (s1 and s2 and s4) or \
        #         s4 and not (s1 and s2 and s3)):
        #if s1 and s2 and s3 and s4:
            if d1 < thickness or d2< thickness or d3 < thickness or d4 < thickness:
                return True
            else:
                return False
        else:
            return False
        # if s1:
        #     return True

    ### this is used for farms
    @staticmethod
    def get_sign(v1, x2, y2, px, py, negation=False, include_zero=False, threshold=True):
        v2 = (x2 - px, y2 - py)
        # Vector 2
        xp = v1[0] * v2[1] - v1[1] * v2[0]  # Cross product
        xps = v1[0] * v2[0] + v1[1] * v2[1]  # scalar/dot product

        v1d = math.sqrt(v1[0] * v1[0] + v1[1] * v1[1])
        v2d = math.sqrt(v2[0] * v2[0] + v2[1] * v2[1])

        w = xps / v1d
        if math.fabs(v2d - w) < 0.0001:
            d = 0
        else:
            d = math.sqrt(v2d ** 2 - w ** 2)

        if negation:
            if xp < 0:
                return True, d

            else:
                return False, d
        else:
            if xp >= 0:
                return True, d
            else:
                return False, d

        # other calculation based on C, but missing the px, shift
        # if xp >= 0:
        #     return True
        # else:
        #     return False
        # if xp >= 0:
        #     A = v1[1]
        #     B = v1[0]
        #     C = v1[0] * v2[1] - v1[1] * v2[0]
        #
        #     d_proper = abs(A * px + B * py + C) / math.sqrt(A * A + B * B)
        #     if include_zero:
        #         print(d_proper)
        #     #return True
        #     if d_proper<10:
        #         return True
        #     else:
        #         return False
        # else:
        #     return False

    ### this is used for farms
    def option5_where(self, corner_coords, data, is_mask=False, indexes=None, dotted=False):
        def myfunc(r, g, b, y, x):
            if not is_mask:
                condition = r > rgb_threshold[0] and b > rgb_threshold[2]
                #condition = r == 255 and g == 0 and b == 255

            else:
                condition = r == 255 and g == 0 and b == 255

            # if y == 336 and x == 95 and self.get_line_params(corner_coords, x, y):
            #     a=2
            if self.get_line_params(corner_coords, x, y) and condition:
                if dotted:
                    if x%3 !=0 and y%3!=0:
                        return True
                    else:
                        return False
                return True
            else:
                return False

        if indexes is None:
            y, x = np.meshgrid(np.arange(data.shape[0]), np.arange(data.shape[1]), indexing='ij')
            vfunc = np.vectorize(myfunc)
            indexes = np.where(vfunc(data[:, :, 0], data[:, :, 1], data[:, :, 2], y, x))

        if not is_mask:
            data[indexes] = shadow_color  # slower
        else:
            data[indexes] = shadow_color_mask  #
        #data[336,95] =  np.array([0, 255, 0])
        return indexes

diamond7 = Diamond(7)
diamond5 = Diamond(5)
diamond6 = Diamond(6)
diamond4 = Diamond(4)
diamond3 = Diamond(3)
diamond2 = Diamond(2)
diamond1 = Diamond(1)
diamond0 = Diamond(0)
diamond8 = Diamond(8)
diamond9 = Diamond(9)
diamond10 = Diamond(10)
diamond11 = Diamond(11)
diamond12 = Diamond(12)
diamond16 = Diamond(16)
diamond17 = Diamond(17)
diamond2_5 = Diamond(3, do_center_offset=False)
diamond1_5 = Diamond(1.5, off=0, do_center_offset=False)
diamond0_5 = Diamond(0.5, off=0, do_center_offset=False)


diamond0_25 = Diamond(0.15625, off=0, do_center_offset=False)

a=3