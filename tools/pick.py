import fetch
M={'models-apparel-and-personal-items':'medical_box vintage_crutches_01 vintage_suitcase wheelchair_01'.split(),
'models-containers-and-storage':'Barrel_01 CheeseBox_01 barrel_03 cardboard_box_01 cement_bag metal_jerrycan treasure_chest wicker_basket_01 wicker_basket_02 wine_barrel_01 wooden_bucket_01 wooden_crate_01 wooden_crate_02'.split(),
'models-decor-and-art':'antique_ceramic_vase_01 brass_vase_01 brass_vase_03 bull_head carved_wooden_elephant ceramic_vase_01 ceramic_vase_02 chinese_screen_panels fancy_picture_frame_01 fancy_picture_frame_02 gothic_statue hanging_picture_frame_03 horse_head marble_bust_01 ornate_mirror_01 vintage_telephone_wall_clock'.split(),
'models-electronics-and-appliances':'Television_01 alarm_clock_01 barrel_stove electric_stove mantel_clock_01 scandinavian_masonry_heater vintage_electric_kettle vintage_grandfather_clock_01 vintage_microscope'.split(),
'models-food-and-kitchen':'brass_goblets brass_pan_01 brass_pot_01 carrot_cake ceramic_pot metal_jug pot_enamel_01 tea_set_01'.split(),
'models-furniture':'ArmChair_01 BarberShopChair_01 ClassicConsole_01 CoffeeTable_01 GothicBed_01 GothicCabinet_01 GothicCommode_01 GreenChair_01 Rockingchair_01 Sofa_01 WoodenChair_01 WoodenTable_03 dining_table gallinera_table hand_truck old_bed_frame painted_wooden_bench painted_wooden_cabinet painted_wooden_cabinet_02 painted_wooden_chair_01 painted_wooden_chair_02 painted_wooden_nightstand painted_wooden_shelves painted_wooden_stool round_wooden_table_01 side_table_tall_01 small_wooden_table_01 steel_frame_shelves_03 tool_cart vintage_cabinet_01 vintage_day_bed vintage_wooden_drawer_01 wooden_bookshelf_worn wooden_stool_01 worn_metal_rack'.split(),
'models-industrial-and-infrastructure':'power_box_01'.split(),
'models-leisure':'Ukulele_01 dirty_football rubber_duck_toy'.split(),
'models-lighting':'Chandelier_01 Chandelier_02 Chandelier_03 Lantern_01 brass_candleholders caged_hanging_light hanging_industrial_lamp industrial_pipe_lamp lantern_chandelier_01 vintage_flashlight vintage_oil_lamp'.split(),
'models-tools-and-equipment':'bench_vice_01 bolt_cutters_01 crowbar_01 handsaw_wood metal_tool_chest metal_toolbox old_drill_press plunger rusted_spade_01 spinning_wheel_01 wooden_axe_02 wooden_broom wooden_hammer_01 wooden_ladder'.split(),
'models-vehicles-and-transport':'covered_car old_tyre rusted_wheel_rim_01'.split(),
'models-weapons':'bolt_action_rifle_7_62'.split()}
T={'textures-ceramic':'interior_tiles long_white_tiles worn_tile_floor'.split(),
'textures-concrete':'blue_plaster_weathered concrete_floor_worn_001'.split(),
'textures-concrete-2':'cracked_concrete_wall damaged_plaster garage_floor'.split(),
'textures-concrete-3':'plaster_stone_wall_02 white_plaster_rough_01'.split(),
'textures-metal':'rusty_metal_02 rusty_metal_04'.split(),
'textures-paper-and-card':'decrepit_wallpaper'.split(),
'textures-textiles-and-leather':'dirty_carpet'.split(),
'textures-textiles-and-leather-2':'quatrefoil_jacquard_fabric rough_linen velour_velvet'.split(),
'textures-wood':'dark_wood'.split(),
'textures-wood-2':'herringbone_parquet old_wood_floor old_wooden_floor_02'.split(),
'textures-wood-3':'weathered_planks wood_cabinet_worn_long wood_floor_worn'.split(),
'textures-wood-4':'wood_table_worn wooden_garage_door wooden_panels'.split()}
if __name__=='__main__':
    j=[]
    for s,l in M.items():
        ns=fetch.names(s)
        for m in l: j+=[(s,p) for p in ns if p.startswith(m+'/1k/')]
    for s,l in T.items():
        ns=fetch.names(s)
        for m in l: j+=[(s,p) for p in ns if p.startswith(m+'/1k/') and any(k in p for k in('_diff_','_diffuse_','_col','_nor_gl_','_arm_'))]
    fetch.run(j)
