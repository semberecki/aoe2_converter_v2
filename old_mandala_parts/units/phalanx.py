# nie uzywane, jest dobrze po przeskalowaniu
from utils import INPUT_DIR, OUTPUT_DIR


class phalanx():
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
    pattern45_30_walk = [
        1, 2, 4, 5, 7,
        8, 10, 11, 13, 14,
        16, 17, 19, 20, 22,
        23, 25, 26, 28, 29,
        31, 32, 34, 35, 37,
        38, 40, 42, 44, 45
    ]
    pattern_30_attack = [
        1, 3, 5, 7, 8,
        9, 10, 11, 12, 13,
        14, 15, 16, 17, 18,
        19, 20, 21, 22, 23,
        24, 25, 26, 27, 28,
        29, 30, 30, 30, 30
    ]
    pattern30 = [

        1, 2, 3, 4, 5, 6, 7, 8, 9, 10,
        11, 12, 13, 14, 15, 16, 17, 18, 19, 20,
        21, 22, 23, 24, 25, 26, 27, 28, 29, 30
    ]
    pattern60_30 = [1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23, 25, 27, 29, 31, 33, 35, 37, 39, 41, 43, 45, 47, 49, 51,
                    53, 55, 57, 59]

    pattern30_60 = [1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13, 14, 14, 15, 15, 16, 16,
         17, 17, 18, 18, 19, 19, 20, 20, 21, 21, 22, 22, 23, 23, 24, 24, 25, 25, 26, 26, 27, 27, 28, 28, 29, 29, 30, 30]
    input_file_idle = "phalanx/idle/u_all_phalanx_idleA_x2.slx"
    output_file_idle_temp = ["phalanx/idle/u_all_phalanx_idleA_x2_temp.slx", ]
    output_file_idle = [
        "phalanx/idle/v1_u_inf_manatarms_idleA_x2.slx",
        "phalanx/idle/v1_u_inf_longswordsman_idleA_x2.slx",
                        ]

    input_file_attack = "phalanx/attack/u_all_phalanx_attackA_x2.slx"
    output_file_attack = ["phalanx/attack/v1_u_inf_manatarms_attackA_x2.slx", ]

    input_file_death = "phalanx/death/u_all_phalanx_deathA_x2.slx"
    output_file_death = ["phalanx/death/v1_u_inf_manatarms_deathA_x2.slx", ]

    input_file_walk = "phalanx/walk/u_all_phalanx_walkA_x2.slx"
    input_file_walk_test_org = "phalanx/walk/u_all_phalanx_walkA_x2.slx"
    output_file_walk_temp = ["phalanx/walk/u_all_phalanx_walkA_x2_temp.slx", ]
    output_file_walk = ["phalanx/walk/v1_u_inf_manatarms_walkA_x2.slx", ]

    # input_file_idle_x4 = "aoe1_converter/phalanx-aoe1/u_all_phalanx_idleA_x4/u_all_phalanx_idleA_x4.slx"
    # output_file_idle_x4 = ["aoe1_converter/phalanx-aoe1/u_all_phalanx_idleA_x4/v1_u_inf_manatarms_idleA_x2.slx", ]
