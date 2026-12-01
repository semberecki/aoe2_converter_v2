# nie uzywane, jest dobrze po przeskalowaniu
from utils import INPUT_DIR, OUTPUT_DIR


class legion():
    # 23(45)->16(30)
    pattern45_30_attack = [
        1, 2, 4, 5, 7,
        8, 10, 11, 13, 14,
        16, 17, 19, 20, 22,
        23, 25, 26, 28, 29,
        31, 32, 34, 35, 37,
        38, 40, 41, 43, 44
    ]

    pattern45_30_attack_v2 = [
        1, 3, 5, 7, 9,
        11, 13, 15, 16, 17,
        18, 19, 20, 21, 22,
        23, 24, 25, 26, 27,
        28, 29, 31, 33, 35,
        37, 39, 41, 43, 45
    ]

    pattern45_30_attack_v3 = [
        1, 3, 5, 7, 9,
        11, 13, 15, 16, 17,
        18, 19, 20, 21, 22,
        23, 24, 25, 26, 27,
        28, 29, 31, 32, 34,
        36, 38, 40, 42, 44
    ]


    input_file_attack = "u_inf_champion_legion_attackA_x2.slx"
    output_file_attack = ["u_inf_militia_attackA_x2.slx",
                          "v2_u_inf_militia_attackA_x2.slx",
                          "v3_u_inf_militia_attackA_x2.slx"]
    # input_file_idle = "legion_expanded/u_all_longsword_idleA_x4.slx"
    # #output_file_idle_temp = ["phalanx/u_all_phalanx_idleA_x2_temp.slx", ]
    # output_file_idle = ["legion_expanded/v1_u_inf_manatarms_idleA_x2.slx", ]
