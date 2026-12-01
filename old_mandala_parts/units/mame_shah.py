# nie uzywane, jest dobrze po przeskalowaniu
from utils import INPUT_DIR, OUTPUT_DIR


class mame_shah():
    pattern30_60 = [
        1, 1, 2, 2, 3, 3, 4, 4, 5, 5,
        6, 6, 7, 7, 8, 8, 9, 9, 10, 10,
        11, 11, 12, 12, 13, 13, 14, 14, 15, 15,
        16, 16, 17, 17, 18, 18, 19, 19, 20, 20,
        21, 21, 22, 22, 23, 23, 24, 24, 25, 25,
        26, 26, 27, 27, 28, 28, 29, 29, 30, 30
    ]

    pattern30_60_v2 = [
        1, 1, 2, 2, 3, 3, 4, 4, 5, 5,
        6, 6, 7, 7, 8, 8, 9, 9, 10, 10,
        10, 11, 11, 11, 12, 12, 12, 13, 13, 13,
        14, 15, 16, 17,
                        18, 18, 19, 19, 20, 20,
        21, 21, 22, 22, 23, 23, 24, 24, 25, 25,
        26, 26, 27, 27, 28, 28, 29, 29, 30, 30
    ]

    pattern30_60_v3 = [
        1, 1, 2, 2, 3, 3, 4, 4, 5, 5,
        6, 6, 7, 7, 8, 8, 9, 9, 10, 10,
        11, 11, 12, 12, 13, 13, 13, 14, 14, 14,
        15, 16, 17, 18,
                        18, 18, 19, 19, 20, 20,
        21, 21, 22, 22, 23, 23, 24, 24, 25, 25,
        26, 26, 27, 27, 28, 28, 29, 29, 30, 30
    ]

    pattern30_60_v4 = [
        1, 1, 2, 2, 3, 3, 4, 4, 5, 5,
        6, 6, 7, 7, 8, 8, 9, 9, 10, 10,
        11, 12, 12, 13, 13, 13, 14, 14, 14,15,
        16, 17, 17, 18,
                        18, 18, 19, 19, 20, 20,
        21, 21, 22, 22, 23, 23, 24, 24, 25, 25,
        26, 26, 27, 27, 28, 28, 29, 29, 30, 30
    ]

    pattern30_60_v5 = [
        1, 1, 2, 2, 3, 3, 4, 4, 5, 5,
        6, 6, 7, 7, 8, 8, 9, 9, 10, 10,
        11, 11, 12, 12, 13, 13, 14, 14, 15,16,
        17, 17, 18, 18,
                        19, 19, 19, 20, 20, 20,
        21, 21, 22, 22, 23, 23, 24, 24, 25, 25,
        26, 26, 27, 27, 28, 28, 29, 29, 30, 30
    ]
    pattern30_60_v6 = [
        1, 1, 2, 2, 3, 3, 4, 4, 5, 5,
        6, 6, 7, 7, 8, 8, 9, 9, 10, 10,
        11, 11, 12, 12, 13, 13, 14, 15, 16,17,
        17, 18, 18, 18,
                        19, 19, 19, 20, 20, 20,
        21, 21, 22, 22, 23, 23, 24, 24, 25, 25,
        26, 26, 27, 27, 28, 28, 29, 29, 30, 30
    ]

    # to jest prawie to
    pattern30_60_v7 = [
        1, 1, 2, 2, 3, 3, 4, 4, 5, 5,
        6, 6, 7, 7, 8, 8, 9, 9, 10, 11,
        12, 13, 14, 15, 16, 17, 17, 17, 18, 18,
        18, 19, 19, 19,
                        20, 20, 20, 21, 21, 21,
        22, 22, 22, 23, 23, 23, 24, 24, 25, 25,
        26, 26, 27, 27, 28, 28, 29, 29, 30, 30
    ]

    pattern30_60_v8 = [ # 9 , od 9 single
        1, 1, 2, 2, 3, 3, 4, 4, 5, 5,
        6, 6, 7, 7, 8, 8, 9, 10, 11,
        12, 13, 14, 15, 16, 17, 17, 17, 18, 18,
        18, 19, 19, 19,
                        20, 20, 20, 21, 21, 21,
        22, 22, 22, 23, 23, 23, 24, 24, 24, 25, 25,
        26, 26, 27, 27, 28, 28, 29, 29, 30, 30
    ]

    pattern30_60_v9 = [ # 8 single
        1, 1, 2, 2, 3, 3, 4, 4, 5, 5,
        6, 6, 7, 7, 8, 9, 10, 11,
        12, 13, 14, 15, 16, 17, 17, 17, 18, 18,
        18, 19, 19, 19,
                        20, 20, 20, 21, 21, 21,
        22, 22, 22
        , 23, 23, 23,
        24, 24, 24,
        25, 25, 25,
        26, 26,
        27, 27, 28, 28, 29, 29, 30, 30
    ]

    pattern30_60_v10 = [ # 7 single
        1, 1, 2, 2, 3, 3, 4, 4, 5, 5,
        6, 6, 7, 8, 9, 10, 11,
        12, 13, 14, 15, 16, 17, 17, 17, 18, 18,
        18, 19, 19, 19,
                        20, 20, 20, 21, 21, 21,
        22, 22, 22,
        23, 23, 23,
        24, 24, 24,
        25, 25, 25,
        26, 26, 26,
        27, 27,
        28, 28, 29, 29, 30, 30
    ]

    pattern30_60_v11 = [ # 6 single
        1, 1, 2, 2, 3, 3, 4, 4, 5, 5,
        6,  7, 8, 9, 10, 11,
        12, 13, 14, 15, 16, 17, 17, 17, 18, 18,
        18, 19, 19, 19,
                        20, 20, 20, 21, 21, 21,
        22, 22, 22,
        23, 23, 23,
        24, 24, 24,
        25, 25, 25,
        26, 26, 26,
        27, 27, 27,
        28, 28,
        29, 29, 30, 30
    ]


    pattern30_60_v12 = [ # 5 single
        1, 1, 2, 2, 3, 3, 4, 4, 5,
        6,  7, 8, 9, 10, 11,
        12, 13, 14, 15, 16, 17, 17, 17, 18, 18,
        18, 19, 19, 19,
                        20, 20, 20, 21, 21, 21,
        22, 22, 22,
        23, 23, 23,
        24, 24, 24,
        25, 25, 25,
        26, 26, 26,
        27, 27, 27,
        28, 28, 28,
        29, 29,
        30, 30
    ]


    pattern30_60_v13 = [ # 4 single
        1, 1, 2, 2, 3, 3, 4, 5,
        6,  7, 8, 9, 10, 11,
        12, 13, 14, 15, 16, 17, 17, 17, 18, 18,
        18, 19, 19, 19,
                        20, 20, 20, 21, 21, 21,
        22, 22, 22,
        23, 23, 23,
        24, 24, 24,
        25, 25, 25,
        26, 26, 26,
        27, 27, 27,
        28, 28, 28,
        29, 29, 29,
        30, 30
    ]



    pattern30_60_v14max = [ # max , 3 single
        1, 1, 2, 2, 3, 4, 5,
        6, 7, 8, 9, 10, 11,
        12, 13, 14, 15, 16, 17, 17, 17, 18, 18,
        18, 19, 19, 19,
                        20, 20, 20, 21, 21, 21,
        22, 22, 22, 23, 23, 23, 24, 24, 24, 25, 25, 25,
        26, 26, 26, 27, 27, 27, 28, 28, 28, 29, 29, 29, 30, 30, 30
    ]



    # 17 jest w dole

    # 14->31
    # 15->32
    # 16->33
    # 17->34


    # input_file_attack = "mame/u_cav_hero_ismail_attackA_x2/u_cav_hero_ismail_attackA_x2.slx"
    # output_file_attack = [
    #     "mame/u_cav_hero_ismail_attackA_x2/v1_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cav_hero_ismail_attackA_x2/v2_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cav_hero_ismail_attackA_x2/v3_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cav_hero_ismail_attackA_x2/v4_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cav_hero_ismail_attackA_x2/v5_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cav_hero_ismail_attackA_x2/v6_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cav_hero_ismail_attackA_x2/v7_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cav_hero_ismail_attackA_x2/v8_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cav_hero_ismail_attackA_x2/v9_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cav_hero_ismail_attackA_x2/v10_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cav_hero_ismail_attackA_x2/v11_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cav_hero_ismail_attackA_x2/v12_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cav_hero_ismail_attackA_x2/v13_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cav_hero_ismail_attackA_x2/v14_u_cav_hero_ismail_attackA_x2.slx",
    # ]

    # input_file_attack = "mame/u_cam_mameluke_elite_attackA_x2/u_cam_mameluke_elite_attackA_x2.slx"
    # output_file_attack = [
    #     "mame/u_cav_hero_ismail_attackA_x2/v1_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cav_hero_ismail_attackA_x2/v2_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cav_hero_ismail_attackA_x2/v3_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cav_hero_ismail_attackA_x2/v4_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cav_hero_ismail_attackA_x2/v5_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cav_hero_ismail_attackA_x2/v6_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cav_hero_ismail_attackA_x2/v7_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cav_hero_ismail_attackA_x2/v8_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cav_hero_ismail_attackA_x2/v9_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cav_hero_ismail_attackA_x2/v10_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cav_hero_ismail_attackA_x2/v11_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cav_hero_ismail_attackA_x2/v12_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cav_hero_ismail_attackA_x2/v13_u_cav_hero_ismail_attackA_x2.slx",
    #     "mame/u_cam_mameluke_elite_attackA_x2/v14_u_cam_mameluke_elite_attackA_x2.slx"
    # ]

    input_file_attack = "mame/u_cam_mameluke_elite_attackA_x2/u_cam_mameluke_elite_attackA_x2.slx"
    output_file_attack = [
        "mame/u_cav_hero_ismail_attackA_x2/v1_u_cav_hero_ismail_attackA_x2.slx",
        "mame/u_cav_hero_ismail_attackA_x2/v2_u_cav_hero_ismail_attackA_x2.slx",
        "mame/u_cav_hero_ismail_attackA_x2/v3_u_cav_hero_ismail_attackA_x2.slx",
        "mame/u_cav_hero_ismail_attackA_x2/v4_u_cav_hero_ismail_attackA_x2.slx",
        "mame/u_cav_hero_ismail_attackA_x2/v5_u_cav_hero_ismail_attackA_x2.slx",
        "mame/u_cav_hero_ismail_attackA_x2/v6_u_cav_hero_ismail_attackA_x2.slx",
        "mame/u_cav_hero_ismail_attackA_x2/v7_u_cav_hero_ismail_attackA_x2.slx",
        "mame/u_cav_hero_ismail_attackA_x2/v8_u_cav_hero_ismail_attackA_x2.slx",
        "mame/u_cav_hero_ismail_attackA_x2/v9_u_cav_hero_ismail_attackA_x2.slx",
        "mame/u_cav_hero_ismail_attackA_x2/v10_u_cav_hero_ismail_attackA_x2.slx",
        "mame/u_cav_hero_ismail_attackA_x2/v11_u_cav_hero_ismail_attackA_x2.slx",
        "mame/u_cav_hero_ismail_attackA_x2/v12_u_cav_hero_ismail_attackA_x2.slx",
        "mame/u_cav_hero_ismail_attackA_x2/v13_u_cav_hero_ismail_attackA_x2.slx",
        "mame/u_cam_mameluke_elite_attackA_x2/v14_u_cam_mameluke_elite_attackA_x2.slx"
    ]