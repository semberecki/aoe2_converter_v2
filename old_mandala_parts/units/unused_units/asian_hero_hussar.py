# jest dobrze. bez modyfikcaji
class asia_hero():
    attack_pattern = [
        # hussar atak 17(30)- miecz przed updatki do prostopadlej, asian 33(60)->17(30) najlepszy jest 33 jako 17 - usuwanie jest od drugiego
        # dlatego zaden z patternow nie jest dobry, najlepszy originalny co dwa
        [1, 3, 5, 7, 9,
         11, 13, 15, 17, 19,
         21, 23, 25, 27, 29,
         33, 34, 35, 37, 39,
         41, 43, 45, 47, 49,
         51, 53, 55, 57, 59],
        [1, 2, 4, 6, 8, 10,
         12, 14, 16, 18, 20,
         22, 24, 26, 28, 30,
         32, 34, 36, 38, 40,
         42, 44, 46, 48, 50,
         52, 54, 56, 58]

    ]

    input_file_attack = "u_cav_hero_asian_attackA_x2.slx"
    output_file_attack = ["aoe2_slx_output/v1_u_cav_hussar_attackA_x2.slx"]
