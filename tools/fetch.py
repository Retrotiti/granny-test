from paths import ROOT,WORK
import subprocess,sys,os,concurrent.futures as cf,urllib.request,ssl
B=WORK+'cc0/'
ctx=ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
def names(s): return open(B+f'ph-{s}.names').read().split('\n')
def get(s,p):
    o=B+'files/'+p
    if os.path.exists(o) and os.path.getsize(o)>0: return 0
    os.makedirs(os.path.dirname(o),exist_ok=True)
    u=f'https://raw.githubusercontent.com/zuujis-cc0/polyhaven-{s}/HEAD/'+urllib.request.quote(p)
    for k in range(3):
        try:
            d=urllib.request.urlopen(u,context=ctx,timeout=40).read(); open(o,'wb').write(d); return len(d)
        except Exception as e: err=e
    print('FAIL',p,err); return 0
def run(jobs):
    with cf.ThreadPoolExecutor(16) as ex: t=sum(ex.map(lambda a:get(*a),jobs)); print(len(jobs),'files',round(t/1e6,1),'MB')
M={'models-furniture':'ArmChair_01 ClassicConsole_01 ClassicNightstand_01 CoffeeTable_01 GothicBed_01 GothicCabinet_01 GothicCommode_01 Rockingchair_01 Sofa_01 sofa_03 WoodenChair_01 WoodenTable_02 dining_chair_02 dining_table drawer_cabinet old_bed_frame painted_wooden_cabinet painted_wooden_cabinet_02 painted_wooden_chair_01 painted_wooden_nightstand painted_wooden_shelves painted_wooden_stool painted_wooden_table vintage_cabinet_01 vintage_day_bed vintage_wooden_drawer_01 wooden_bookshelf_worn steel_frame_shelves_01 steel_frame_shelves_03 worn_metal_rack'.split(),
'models-electronics-and-appliances':'Television_01 vintage_grandfather_clock_01 mantel_clock_01 electric_stove barrel_stove vintage_electric_kettle alarm_clock_01 vintage_microwave'.split(),
'models-decor-and-art':'antique_ceramic_vase_01 brass_vase_01 ceramic_vase_01 fancy_picture_frame_01 fancy_picture_frame_02 hanging_picture_frame_01 hanging_picture_frame_02 hanging_picture_frame_03 ornate_mirror_01 standing_picture_frame_01 vintage_telephone_wall_clock marble_bust_01'.split(),
'models-lighting':'Chandelier_01 Chandelier_02 Chandelier_03 Lantern_01 caged_hanging_light desk_lamp_arm_01 hanging_industrial_lamp industrial_pipe_lamp lightbulb_01 pull_chain_light_socket vintage_flashlight vintage_oil_lamp wooden_lantern_01 brass_candleholders'.split(),
'models-tools-and-equipment':'crowbar_01 bolt_cutters_01 cross_pein_hammer ladder_sectioned_01 wooden_ladder metal_toolbox metal_tool_chest spinning_wheel_01 wooden_broom wooden_axe pipe_wrench handsaw_wood'.split(),
'models-vehicles-and-transport':'covered_car old_tyre rusted_wheel_rim_01'.split(),
'models-containers-and-storage':'metal_jerrycan metal_jerrycan_green treasure_chest wooden_crate_01 wooden_crate_02 cardboard_box_01 wicker_basket_01 wooden_bucket_01 wine_barrel_01 Barrel_01'.split(),
'models-architecture':'rollershutter_door'.split(),
'models-apparel-and-personal-items':'wheelchair_01 vintage_suitcase vintage_crutches_01'.split(),
'models-food-and-kitchen':'brass_pan_01 brass_pot_01 pot_enamel_01 tea_set_01 wine_bottles_01 jug_01 wooden_cutting_board'.split(),
'models-industrial-and-infrastructure':'modular_pipes power_box_01'.split(),
'models-weapons':'bolt_action_rifle_7_62 service_pistol'.split()}
T={'textures-wood':'dark_paneled_wood dark_wood dark_wooden_planks distressed_painted_planks black_painted_planks'.split(),'textures-wood-2':'herringbone_parquet old_wood_floor old_wooden_floor_01 old_wooden_floor_02 old_planks_02 medieval_wood'.split(),
'textures-wood-3':'wood_floor_worn rough_pine_door wood_cabinet_worn_long wood_floor weathered_planks wood_peeling_paint_weathered stained_pine'.split(),'textures-wood-4':'wood_table_worn wooden_garage_door worn_planks wooden_panels wood_planks_dirt'.split(),
'textures-ceramic':'worn_tile_floor dirty_tiles long_white_tiles old_mosaic_floor interior_tiles'.split(),'textures-concrete':'ceiling_interior concrete_floor_worn_001 blue_plaster_weathered concrete_wall_004 beige_wall_001'.split(),
'textures-concrete-2':'damaged_plaster garage_floor peeling_painted_wall cracked_concrete_wall painted_plaster_wall'.split(),'textures-concrete-3':'white_plaster_rough_01 plastered_wall rough_plaster_broken plastered_wall_04'.split(),
'textures-paper-and-card':['decrepit_wallpaper'],'textures-metal':'rusty_metal_02 rusty_painted_metal green_metal_rust rusty_metal_04'.split(),'textures-textiles-and-leather':'dirty_carpet floral_jacquard crepe_satin book_pattern'.split(),'textures-textiles-and-leather-2':'velour_velvet rough_linen quatrefoil_jacquard_fabric'.split(),'textures-textiles-and-leather-3':['wool_boucle']}
if __name__=='__main__':
    j=[]
    for D in (M,T):
        for s,l in D.items():
            ns=names(s)
            for m in l:
                pv=[n for n in ns if n.startswith('previews/') and os.path.splitext(os.path.basename(n))[0].lower()==m.lower()]
                if not pv: pv=[n for n in ns if n.startswith('previews/') and m.lower() in n.lower()][:1]
                j+=[(s,p) for p in pv]
    run(j)
