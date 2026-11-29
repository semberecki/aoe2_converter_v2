from aoe1_converter.mandala_options2 import diamond5


def draw_big_diamonds(draw, trans_data):
    tile = [
        (trans_data['corner_coords'][0].x, trans_data['corner_coords'][0].y),
        (trans_data['corner_coords'][1].x, trans_data['corner_coords'][1].y),
        (trans_data['corner_coords'][2].x, trans_data['corner_coords'][2].y),
        (trans_data['corner_coords'][3].x, trans_data['corner_coords'][3].y)
    ]
    draw.polygon(tile, fill=None, outline="black", width=1)
    tile_small = [
        (trans_data['corner_coords_small'][0].x, trans_data['corner_coords_small'][0].y),
        (trans_data['corner_coords_small'][1].x, trans_data['corner_coords_small'][1].y),
        (trans_data['corner_coords_small'][2].x, trans_data['corner_coords_small'][2].y),
        (trans_data['corner_coords_small'][3].x, trans_data['corner_coords_small'][3].y)
    ]
    draw.polygon(tile_small, fill=None, outline="yellow", width=1)
    return tile


def get_draw_filling_grid_lines(tiles, trans_data, offset1=2):
    i=tiles



    off_x = 96 + i * 96
    off_y = 48 + i * 48

    tile0 = [(trans_data['corner_coords_0'][0].x + off_x, trans_data['corner_coords_0'][0].y + off_y),
             (trans_data['corner_coords_0'][1].x + off_x, trans_data['corner_coords_0'][1].y + off_y),
             (trans_data['corner_coords_0'][2].x + off_x, trans_data['corner_coords_0'][2].y + off_y),
             (trans_data['corner_coords_0'][3].x + off_x, trans_data['corner_coords_0'][3].y + off_y)]

    off_x = 96 + i * 96+offset1
    off_y = 48 + i * 48-offset1

    tile1 = [(trans_data['corner_coords_0'][0].x - off_x, trans_data['corner_coords_0'][0].y + off_y),
             (trans_data['corner_coords_0'][1].x - off_x, trans_data['corner_coords_0'][1].y + off_y),
             (trans_data['corner_coords_0'][2].x - off_x, trans_data['corner_coords_0'][2].y + off_y),
             (trans_data['corner_coords_0'][3].x - off_x, trans_data['corner_coords_0'][3].y + off_y)]

    off_x = 96 + i * 96
    off_y = 48 + i * 48

    tile2 = [(trans_data['corner_coords_0'][0].x - off_x, trans_data['corner_coords_0'][0].y - off_y),
             (trans_data['corner_coords_0'][1].x - off_x, trans_data['corner_coords_0'][1].y - off_y),
             (trans_data['corner_coords_0'][2].x - off_x, trans_data['corner_coords_0'][2].y - off_y),
             (trans_data['corner_coords_0'][3].x - off_x, trans_data['corner_coords_0'][3].y - off_y)]

    off_x = 96 + i * 96
    off_y = 48 + i * 48

    tile3 = [(trans_data['corner_coords_0'][0].x + off_x, trans_data['corner_coords_0'][0].y - off_y),
             (trans_data['corner_coords_0'][1].x + off_x, trans_data['corner_coords_0'][1].y - off_y),
             (trans_data['corner_coords_0'][2].x + off_x, trans_data['corner_coords_0'][2].y - off_y),
             (trans_data['corner_coords_0'][3].x + off_x, trans_data['corner_coords_0'][3].y - off_y)]

    return tile0, tile1, tile2, tile3


def draw_support_grid_lines(draw, trans_data, tiles=7):
    for i in range(tiles):
        off_x = 96 + i * 96
        off_y = 48 + i * 48

        tile0 = [(trans_data['corner_coords_0'][0].x + off_x, trans_data['corner_coords_0'][0].y + off_y),
                 (trans_data['corner_coords_0'][1].x + off_x, trans_data['corner_coords_0'][1].y + off_y),
                 (trans_data['corner_coords_0'][2].x + off_x, trans_data['corner_coords_0'][2].y + off_y),
                 (trans_data['corner_coords_0'][3].x + off_x, trans_data['corner_coords_0'][3].y + off_y)]
        draw.polygon(tile0, fill=None, outline="yellow", width=1)
    for i in range(tiles):
        off_x = 96 + i * 96
        off_y = 48 + i * 48

        tile0 = [(trans_data['corner_coords_0'][0].x - off_x, trans_data['corner_coords_0'][0].y + off_y),
                 (trans_data['corner_coords_0'][1].x - off_x, trans_data['corner_coords_0'][1].y + off_y),
                 (trans_data['corner_coords_0'][2].x - off_x, trans_data['corner_coords_0'][2].y + off_y),
                 (trans_data['corner_coords_0'][3].x - off_x, trans_data['corner_coords_0'][3].y + off_y)]
        draw.polygon(tile0, fill=None, outline="yellow", width=1)
    for i in range(tiles):
        off_x = 96 + i * 96
        off_y = 48 + i * 48

        tile0 = [(trans_data['corner_coords_0'][0].x - off_x, trans_data['corner_coords_0'][0].y - off_y),
                 (trans_data['corner_coords_0'][1].x - off_x, trans_data['corner_coords_0'][1].y - off_y),
                 (trans_data['corner_coords_0'][2].x - off_x, trans_data['corner_coords_0'][2].y - off_y),
                 (trans_data['corner_coords_0'][3].x - off_x, trans_data['corner_coords_0'][3].y - off_y)]
        draw.polygon(tile0, fill=None, outline="yellow", width=1)
    for i in range(tiles):
        off_x = 96 + i * 96
        off_y = 48 + i * 48

        tile0 = [(trans_data['corner_coords_0'][0].x + off_x, trans_data['corner_coords_0'][0].y - off_y),
                 (trans_data['corner_coords_0'][1].x + off_x, trans_data['corner_coords_0'][1].y - off_y),
                 (trans_data['corner_coords_0'][2].x + off_x, trans_data['corner_coords_0'][2].y - off_y),
                 (trans_data['corner_coords_0'][3].x + off_x, trans_data['corner_coords_0'][3].y - off_y)]
        draw.polygon(tile0, fill=None, outline="yellow", width=1)
    for i in range(5):
        off_x = 192 + i * 96 * 2
        off_y = 96 + i * 48 * 2

        tile0 = [(trans_data['corner_coords_0'][0].x + off_x, trans_data['corner_coords_0'][0].y),
                 (trans_data['corner_coords_0'][1].x + off_x, trans_data['corner_coords_0'][1].y),
                 (trans_data['corner_coords_0'][2].x + off_x, trans_data['corner_coords_0'][2].y),
                 (trans_data['corner_coords_0'][3].x + off_x, trans_data['corner_coords_0'][3].y)]
        draw.polygon(tile0, fill=None, outline="yellow", width=1)

    for i in range(5):
        off_x = 192 + i * 96 * 2
        off_y = 96 + i * 48 * 2

        tile0 = [(trans_data['corner_coords_0'][0].x, trans_data['corner_coords_0'][0].y - off_y),
                 (trans_data['corner_coords_0'][1].x, trans_data['corner_coords_0'][1].y - off_y),
                 (trans_data['corner_coords_0'][2].x, trans_data['corner_coords_0'][2].y - off_y),
                 (trans_data['corner_coords_0'][3].x, trans_data['corner_coords_0'][3].y - off_y)]
        draw.polygon(tile0, fill=None, outline="yellow", width=1)


def draw_support_lines(data, draw, trans_data):
    shape3_anchor = [
        0, trans_data['scaled_new_anchor'][1],
        data.shape[1], trans_data['scaled_new_anchor'][1],
    ]
    shape3_anchor2 = [
        trans_data['scaled_new_anchor'][0], 0,
        trans_data['scaled_new_anchor'][0], data.shape[0],
    ]
    draw_big_diamonds(draw, trans_data)
    draw_support_grid_lines(draw, trans_data)
    # shape5=shape
    # shape2 = [
    #     trans_data['scaled_new_anchor'][0]-r + 96,
    #     trans_data['scaled_new_anchor'][1]-b+129,
    #     trans_data['scaled_new_anchor'][0]+r + 96,
    #     trans_data['scaled_new_anchor'][1]+b-129,
    #
    # ]
    # shape5 = diamond7.get_cornver_points_to_tuple(trans_data['corner_coords'], inverted=False)
    shape5 = diamond5.get_cornver_points_to_tuple(trans_data['corner_coords_7'], inverted=False)
    off = 0
    shape2 = [
        shape5[1][0] - (shape5[1][0] - shape5[0][0]) // 2 + 96,
        shape5[0][1] - (shape5[0][1] - shape5[1][1]) // 2 - off,
        shape5[3][0] + (shape5[2][0] - shape5[3][0]) // 2 + 96,
        shape5[2][1] + (shape5[3][1] - shape5[2][1]) // 2 + off

    ]
    draw.rectangle([shape2[0] - 3, shape2[1] - 3, shape2[0] + 3, shape2[1] + 3], fill="yellow", width=3)
    draw.rectangle([shape2[2] - 3, shape2[3] - 3, shape2[2] + 3, shape2[3] + 3], fill="yellow", width=3)
    return shape3_anchor, shape3_anchor2
