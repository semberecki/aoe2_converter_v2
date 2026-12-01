# nie uzywane, jest dobrze po przeskalowaniu
from utils import INPUT_DIR, OUTPUT_DIR


class composite():
    pattern60 = [
        [1, 2, 3, 4, 5, 6, 7, 8, 9, 10,
         11, 12, 13, 14, 15, 16, 17, 18, 19, 20,
         21, 22, 23, 24, 25, 26, 27, 28, 29, 30,
         31, 32, 33, 34, 35, 36, 37, 38, 39, 40,
         41, 42, 43, 44, 45, 46, 47, 48, 49, 50,
         51, 52, 53, 54, 55, 56, 57, 58, 59, 60]
    ]
    pattern45 = [
        1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30,
        31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45
    ]
    pattern45_30 = [
        1, 2, 4, 5, 7,
        8, 10, 11, 13, 14,
        16, 17, 19, 20, 22,
        23, 25, 26, 28, 29,
        31, 32, 34, 35, 37,
        38, 40, 41, 43, 44
    ]
    # archer 19(30) opuszcza cieciwe, composite 24(45), ale 25 jest widoczniejszy, do 29 śmieciowa strzała leci
    pattern45_30_attack = [
        [
            1, 2, 4, 5, 7,
            8, 10, 11, 13, 14,
            16, 17, 18, 19, 20,
            21, 22, 23, 25, 29,
            31, 33, 35, 37, 39,
            41, 43, 45, 45, 45],
        [
            1, 2, 4, 5, 7,
            8, 10, 11, 13, 14,
            16, 17, 18, 19, 20,
            21, 22, 23, 25, 29,
            30, 31, 32, 33, 35, 37, 39,
            41, 43, 45
        ]

    ]

    pattern30 = [

        [1, 2, 3, 4, 5, 6, 7, 8, 9, 10,
         11, 12, 13, 14, 15, 16, 17, 18, 19, 20,
         21, 22, 23, 24, 25, 26, 27, 28, 29, 30]
    ]
    pattern60_30 = [1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23, 25, 27, 29, 31, 33, 35, 37, 39, 41, 43, 45, 47, 49, 51,
                    53, 55, 57, 59]

    input_file_idle = "slx_input/u_all_composite_bowman_idleA_x2.slx"
    output_file_idle = ["aoe1_slx_output/v1_u_arc_archer_idleA_x2.slx", ]

    input_file_walk = "slx_input/u_all_composite_bowman_walkA_x2.slx"
    output_file_walk_temp = ["aoe1_slx_output/v1_u_arc_archer_walkA_x2_temp.slx", ]
    output_file_walk = ["aoe1_slx_output/v1_u_arc_archer_walkA_x2.slx", ]

    input_file_death = "slx_input/u_all_composite_bowman_deathC_x2.slx"
    output_file_death = ["aoe1_slx_output/v1_u_arc_archer_deathA_x2.slx", ]

    input_file_attack = "slx_input/u_all_composite_bowman_attackA_x2.slx"
    output_file_attack_temp = ["aoe1_slx_output/v2_u_arc_archer_attackA_x2_temp.slx", ]
    output_file_attack = ["aoe1_slx_output/v1_u_arc_archer_attackA_x2.slx",
                          "aoe1_slx_output/v2_u_arc_archer_attackA_x2.slx", ]

    input_file_decay = "slx_input/u_all_composite_bowman_decayC_x2.slx"
    output_file_decay = ["aoe1_slx_output/v1_u_arc_archer_decayA_x2.slx", ]
