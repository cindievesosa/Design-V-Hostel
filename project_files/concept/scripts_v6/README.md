Tree concept diagram v6 (clearer)
1) python3 -I tree_v6_base.py <fruit_tree.png> <Montserrat-500.ttf> base.png   (light denoise, 3x Lanczos, two-pass unsharp mask)
2) python3 -I pastel_v6.py base.png base_pastel.png   (pastel with more contrast than v4)
3) python3 -I roots_v6.py base_pastel.png ../scripts_v5/roots_source.png out.png 770 1728
