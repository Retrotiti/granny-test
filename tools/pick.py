import fetch
M={'models-furniture':'ArmChair_01 ClassicConsole_01 CoffeeTable_01 GothicBed_01 GothicCabinet_01 GothicCommode_01 Rockingchair_01 Sofa_01 dining_table old_bed_frame painted_wooden_cabinet painted_wooden_cabinet_02 painted_wooden_chair_01 painted_wooden_nightstand painted_wooden_stool vintage_cabinet_01 wooden_bookshelf_worn steel_frame_shelves_03 worn_metal_rack'.split(),
'models-electronics-and-appliances':'Television_01 vintage_grandfather_clock_01 mantel_clock_01 electric_stove barrel_stove vintage_electric_kettle alarm_clock_01'.split(),
'models-decor-and-art':'antique_ceramic_vase_01 brass_vase_01 ceramic_vase_01 fancy_picture_frame_01 fancy_picture_frame_02 hanging_picture_frame_03 ornate_mirror_01 vintage_telephone_wall_clock marble_bust_01'.split(),
'models-lighting':'Chandelier_01 Chandelier_02 Chandelier_03 Lantern_01 caged_hanging_light hanging_industrial_lamp vintage_flashlight vintage_oil_lamp brass_candleholders'.split(),
'models-tools-and-equipment':'crowbar_01 bolt_cutters_01 wooden_ladder metal_tool_chest spinning_wheel_01 wooden_broom'.split(),
'models-vehicles-and-transport':'covered_car old_tyre'.split(),
'models-containers-and-storage':'metal_jerrycan treasure_chest wooden_crate_01 wooden_crate_02 cardboard_box_01 wooden_bucket_01 wine_barrel_01 Barrel_01'.split(),
'models-apparel-and-personal-items':'wheelchair_01 vintage_suitcase'.split(),
'models-food-and-kitchen':'brass_pan_01 brass_pot_01 pot_enamel_01 tea_set_01'.split(),
'models-industrial-and-infrastructure':'power_box_01'.split(),'models-weapons':['bolt_action_rifle_7_62']}
T={'textures-wood':['dark_wood','dark_wooden_planks'],'textures-wood-2':['herringbone_parquet','old_wood_floor','old_wooden_floor_02'],'textures-wood-3':['wood_floor_worn','wood_cabinet_worn_long','weathered_planks','rough_pine_door'],'textures-wood-4':['wooden_garage_door','wooden_panels','wood_table_worn'],
'textures-ceramic':['worn_tile_floor','dirty_tiles','long_white_tiles'],'textures-concrete-2':['damaged_plaster','garage_floor','peeling_painted_wall','cracked_concrete_wall'],'textures-concrete':['blue_plaster_weathered','concrete_floor_worn_001'],'textures-concrete-3':['white_plaster_rough_01','plastered_wall','rough_plaster_broken'],
'textures-paper-and-card':['decrepit_wallpaper'],'textures-metal':['rusty_metal_02','rusty_metal_04'],'textures-textiles-and-leather':['floral_jacquard','dirty_carpet'],'textures-textiles-and-leather-2':['rough_linen','velour_velvet','quatrefoil_jacquard_fabric'],'textures-textiles-and-leather-3':['wool_boucle']}
if __name__=='__main__':
    j=[]
    for s,l in M.items():
        ns=fetch.names(s)
        for m in l: j+=[(s,p) for p in ns if p.startswith(m+'/1k/')]
    for s,l in T.items():
        ns=fetch.names(s)
        for m in l: j+=[(s,p) for p in ns if p.startswith(m+'/1k/') and any(k in p for k in('_diff_','_diffuse_','_col','_nor_gl_','_arm_'))]
    fetch.run(j)
