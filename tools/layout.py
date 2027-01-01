"""Plan of the house. Game axes: x east, y up, z south. Metres."""
Z=dict(B=0,L=1,G=2,H=3,S=4,K=5,A=6); ZN=['Chambre','Palier','Chambre de Mamie','Entrée','Salon','Cuisine','Garage']
Y0,YC=0.,2.75; Y1,Y1C=3.,5.6; YB,YBC=-2.9,-.25; X0,X1,XM=0.,9.4,3.4; Z0,Z1,ZM=0.,9.,4.4; SX=1.1; T=.07
# zone: rect x0,x1,z0,z1,floor,ceiling
RECT={'B':(XM,X1,ZM,Z1,Y1,Y1C),'L':(X0,XM,Z0,Z1,Y1,Y1C),'G':(XM,X1,Z0,ZM,Y1,Y1C),'H':(X0,XM,Z0,Z1,Y0,YC),'S':(XM,X1,ZM,Z1,Y0,YC),'K':(XM,X1,Z0,ZM,Y0,YC),'A':(X0,X1,Z0,Z1,YB,YBC)}
DW,DH=.98,2.06
# doors: id, axis of the wall ('x' = wall at constant x), wall coord, centre along wall, floor y, zone a, zone b, hinge side, open direction
DOORS=[('D1','x',XM,7.2,Y0,'H','S',1,1),('D2','x',XM,1.6,Y0,'H','K',-1,1),('D3','z',ZM,8.2,Y0,'K','S',1,1),('D4','x',XM,7.0,Y1,'L','B',1,1),('D5','x',XM,1.4,Y1,'L','G',-1,1),('D6','z',ZM,5.2,Y1,'G','B',-1,1),('D7','z',2.4,.56,Y0,'H','A',-1,-1)]
WW,WH,WS=1.2,1.5,.85
# windows: zone, axis, wall, centre, floor y, boards
WINDOWS=[('S','z',Z1,6.4,Y0,0),('S','x',X1,6.7,Y0,2),('K','x',X1,2.2,Y0,0),('B','z',Z1,6.4,Y1,0),('B','x',X1,6.9,Y1,3),('G','x',X1,2.75,Y1,0),('L','z',Z1,2.0,Y1,0)]
# lamps: zone, light position, drop of the fixture from ceiling, model, scale, colour
LAMPS={'B':(6.1,Y1C-.62,6.7),'L':(2.25,Y1C-.62,3.9),'G':(6.3,Y1C-.62,2.5),'H':(2.25,YC-.62,4.9),'S':(6.4,YC-.66,6.7),'K':(6.3,YC-.62,2.35),'A':(4.0,YBC-.75,4.3)}
GROUPS=[('B','H'),('L','S','A'),('G','K')]
SEC={'K':(5.84,Y0+.985,.565,.05),'B':(7.45,Y1+1.06,4.85,.03),'S':(5.6,Y0+.42,4.72,.12),'A':(2.15,YB+1.02,.75,.13),'G':(8.05,Y1+1.62,4.0,.03)}   # lamp on nightstand, hearth, stove, candles
# props: model, zone, x,y,z, rotY deg, scale, collider ('b' box / None), extra
P=[
# start bedroom
('old_bed_frame','B',8.35,Y1,5.55,180,1,'b',{}),('painted_wooden_nightstand','B',7.45,Y1,4.78,0,1,'b',{}),('vintage_oil_lamp','B',7.45,Y1+.62,4.8,0,.72,None,{'sec':1}),
('GothicCabinet_01','B',4.62,Y1,8.45,180,.93,'b',{'closed':1}),('painted_wooden_chair_01','B',7.55,Y1,8.35,205,1,'b',{}),('vintage_suitcase','B',8.45,Y1,8.55,172,.8,'b',{}),
('hanging_picture_frame_03','B',8.4,Y1+1.75,ZM+T+.005,0,1,None,{}),('fancy_picture_frame_01','B',3.475,Y1+1.6,5.5,90,1,None,{}),('alarm_clock_01','B',7.28,Y1+.62,4.95,20,1,None,{}),
# landing
('vintage_grandfather_clock_01','L',3.12,Y1,4.15,-90,1,'b',{}),('ClassicConsole_01','L',.38,Y1,7.7,90,.85,'b',{}),('antique_ceramic_vase_01','L',.36,Y1+.81,8.05,0,.8,None,{}),
('wheelchair_01','L',2.85,Y1,5.55,-70,.95,'b',{}),('treasure_chest','L',2.1,Y1,.48,0,1.35,'b',{}),('hanging_picture_frame_03','L',T+.005,Y1+1.65,7.3,90,1.2,None,{}),('fancy_picture_frame_02','L',3.325,Y1+1.6,2.9,-90,.9,None,{}),
# grandmother's room
('GothicBed_01','G',7.55,Y1,1.2,0,1.0,'b',{}),('GothicCommode_01','G',7.6,Y1,4.0,180,.95,'b',{}),('ornate_mirror_01','G',7.5,Y1+1.78,ZM-T-.005,180,1.1,None,{}),('spinning_wheel_01','G',8.8,Y1,3.75,200,1,'b',{}),
('brass_candleholders','G',8.02,Y1+1.15,4.02,180,.55,None,{'only':'brass_candleholder_02','sec':1}),('fancy_picture_frame_01','G',3.475,Y1+1.6,3.1,90,1.1,None,{}),('marble_bust_01','G',7.15,Y1+1.15,4.03,160,.75,None,{}),('painted_wooden_chair_01','G',4.0,Y1,3.9,130,1,'b',{}),
# hall
('ClassicConsole_01','H',3.05,Y0,5.5,-90,.9,'b',{}),('marble_bust_01','H',3.08,Y0+.855,5.85,-95,1,None,{}),('vintage_telephone_wall_clock','H',3.325,Y0+1.42,5.15,-90,1,None,{}),('GothicCabinet_01','H',2.93,Y0,3.5,-90,.9,'b',{'closed':1}),
('fancy_picture_frame_02','H',T+.01,Y0+1.65,7.7,90,1,None,{}),('wooden_broom','H',1.3,Y0+.13,.28,15,1,None,{}),('wooden_crate_01','H',.5,Y0,8.55,90,1,'b',{}),
# living room
('Sofa_01','S',5.7,Y0,7.15,180,1.12,'b',{}),('CoffeeTable_01','S',5.65,Y0,6.05,0,.72,'b',{'tint':(.50,.34,.24)}),('ArmChair_01','S',4.15,Y0,5.45,115,1.02,'b',{}),('wooden_bookshelf_worn','S',4.55,Y0,8.62,180,1,'b',{}),
('vintage_cabinet_01','S',8.2,Y0,8.55,180,1,'b',{}),('painted_wooden_stool','S',8.95,Y0,6.35,-90,1.15,'b',{}),('Television_01','S',8.97,Y0+.667,6.35,-90,1,None,{}),('mantel_clock_01','S',5.3,Y0+1.17,4.66,0,1.1,None,{}),('brass_vase_01','S',6.15,Y0+1.17,4.66,0,.55,None,{}),
('fancy_picture_frame_02','S',5.65,Y0+1.95,ZM+T+.005,0,1.1,None,{}),('hanging_picture_frame_03','S',3.475,Y0+1.6,8.2,90,1.1,None,{}),
# kitchen
('electric_stove','K',5.95,Y0,.42,0,1.1,'b',{}),('painted_wooden_cabinet','K',6.95,Y0,.40,0,.95,'b',{}),('painted_wooden_cabinet_02','K',4.15,Y0,3.96,180,.98,'b',{}),('dining_table','K',6.35,Y0,2.72,0,.92,'b',{}),
('painted_wooden_chair_01','K',5.55,Y0,3.78,175,1,'b',{}),('painted_wooden_chair_01','K',7.1,Y0,1.72,10,1,'b',{}),('painted_wooden_chair_01','K',4.85,Y0,2.5,80,1,'b',{}),('brass_pot_01','K',7.2,Y0+1.125,.42,0,1,None,{}),('pot_enamel_01','K',5.84,Y0+.999,.565,30,1,None,{}),
('vintage_electric_kettle','K',6.68,Y0+1.125,.4,40,.9,None,{}),('tea_set_01','K',6.3,Y0+.80,2.65,15,.8,None,{}),('brass_pan_01','K',8.1,Y0+1.72,.10,0,1,None,{'hang':1}),('wooden_bucket_01','K',9.0,Y0,3.9,0,1,'b',{}),
# garage
('covered_car','A',6.7,YB,5.85,0,1,'b',{}),('barrel_stove','A',2.15,YB,.75,0,1,'b',{}),('worn_metal_rack','A',9.0,YB,3.6,-90,1,'b',{}),('steel_frame_shelves_03','A',1.58,YB,3.6,90,.85,'b',{}),('metal_tool_chest','A',3.9,YB+.34,8.55,180,1,None,{}),('wooden_crate_01','A',3.9,YB,8.55,180,1,'b',{}),
('wine_barrel_01','A',8.9,YB,.6,0,1,'b',{}),('wine_barrel_01','A',8.1,YB,.55,70,1,'b',{}),('Barrel_01','A',8.9,YB,1.45,20,1,'b',{}),('old_tyre','A',8.95,YB+.08,8.4,0,1,'b',{'flat':1}),('old_tyre','A',8.93,YB+.24,8.42,30,1,None,{'flat':1}),('old_tyre','A',8.97,YB+.40,8.4,80,1,None,{'flat':1}),
('wooden_ladder','A',2.4,YB,8.3,25,1.15,'b',{}),('wooden_crate_02','A',3.4,YB,.75,90,1,'b',{}),('cardboard_box_01','A',3.25,YB+.45,.7,70,1,None,{}),('cardboard_box_01','A',6.4,YB,.6,15,1.1,'b',{}),('power_box_01','A',9.28,YB+1.5,2.4,-90,1,None,{}),('wooden_bucket_01','A',1.5,YB,5.6,0,1,'b',{}),
]
# places where things can be found: id, zone, x,y,z, label
SPOTS=[('s0','B',8.9,Y1+.02,8.3,'valise'),('s1','B',7.6,Y1+.02,5.9,'pied du lit'),('s2','L',.42,Y1+.82,7.45,'console'),('s3','L',.5,Y1+.02,.55,'coin du palier'),('s4','G',7.62,Y1+1.16,4.0,'commode'),('s5','G',6.2,Y1+.02,.5,'côté du lit'),('s6','G',4.05,Y1+.47,3.85,'chaise'),
('s7','H',3.05,Y0+.87,5.25,'console'),('s8','H',.55,Y0+.36,8.5,'caisse'),('s9','S',5.65,Y0+.39,6.05,'table basse'),('s10','S',9.0,Y0+.02,5.2,'coin du salon'),('s11','S',4.2,Y0+.02,7.9,'pied de la bibliothèque'),('s12','K',6.9,Y0+.82,2.95,'table'),('s13','K',9.02,Y0+.925,.38,'évier'),('s14','K',4.15,Y0+1.06,3.85,'vaisselier'),
('s15','A',3.35,YB+.47,.95,'caisse'),('s16','A',1.6,YB+1.0,3.3,'étagère'),('s17','A',8.95,YB+.95,3.5,'étagère'),('s18','A',4.6,YB+.02,7.9,'sol du garage'),('s19','A',6.6,YB+.4,.6,'carton')]
# hiding places: id, zone, label, stand point, eye position, look yaw (deg, 0 = north)
HIDES=[('h1','B','Sous le lit',(7.55,Y1,5.9),(8.35,Y1+.17,5.5),75),('h2','B',"Dans l'armoire",(4.62,Y1,7.55),(4.62,Y1+1.45,8.3),0),('h3','L','Dans le coffre',(2.1,Y1,1.25),(2.1,Y1+.62,.5),180),('h4','G','Sous le lit de Mamie',(6.45,Y1,1.5),(7.3,Y1+.2,1.5),90),
('h5','H',"Dans l'armoire",(2.0,Y0,3.5),(2.85,Y0+1.4,3.5),90),('h6','K','Sous la table',(6.35,Y0,1.7),(6.35,Y0+.42,2.7),0),('h7','A','Dans la voiture',(5.4,YB,5.9),(6.5,YB+.95,5.6),90)]
SPAWNS=[('G',5.2,Y1,3.2),('S',7.4,Y0,5.6),('K',5.0,Y0,1.5),('A',4.2,YB,6.6),('H',2.2,Y0,1.0)]
PATROL=[('B',6.0,Y1,6.6),('B',4.4,Y1,7.1),('L',2.0,Y1,7.0),('L',2.2,Y1,1.6),('G',5.2,Y1,1.9),('G',6.2,Y1,3.3),('H',2.0,Y0,7.7),('H',2.0,Y0,1.2),('H',1.9,Y0,5.0),('S',4.2,Y0,7.0),('S',7.6,Y0,6.2),('S',7.2,Y0,7.9),('K',4.4,Y0,1.5),('K',8.3,Y0,1.9),('K',7.9,Y0,3.8),('A',3.6,YB,7.4),('A',3.6,YB,2.0),('A',8.3,YB,2.6)]
CREAKS=[(6.2,Y1,7.6,.55),(2.3,Y1,5.0,.5),(1.7,Y1,2.0,.5),(5.3,Y1,2.5,.55),(1.9,Y0,6.1,.5),(7.3,Y0,6.9,.55),(4.2,Y0,6.5,.5)]
CHUTE=dict(x=5.0,z=.07,y=Y1+.55,out=(5.0,YB,1.1),box=(4.62,5.38,0,.62))
STAIRS=dict(up=(T,SX,6.6,Y0,2.4,Y1),down=(T,SX,2.4,Y0,6.6,YB)); HOLE1=(0,SX,2.4,5.5)
FRONT=dict(x=2.35,z=Z1,w=1.05,h=2.12); GDOOR=dict(x=6.7,z=Z1,w=3.2,h=2.2)
# lamp fixtures: model, zone, x,y,z, rot, scale
FIX=[('Chandelier_02','G',6.3,Y1C-.88,2.5,0,.96),('Chandelier_03','H',2.25,YC,4.9,0,.72),('Chandelier_01','S',6.4,YC,6.7,0,1.0),('caged_hanging_light','K',6.3,YC,2.35,0,.86),('hanging_industrial_lamp','A',4.0,YBC+.02,4.3,0,.62)]
BULBS=[('B',6.1,Y1C,6.7),('L',2.25,Y1C,3.9)]
# furniture that opens. model: {part of the model: (kind, how far, what can fit inside, name)}
# slide = drawer (metres), turn = door (degrees around its hinge), tip = lid or oven door (degrees around its lower or back edge)
MOVE={'painted_wooden_nightstand':{'painted_wooden_nightstand_drawer':('slide',.25,'s','tiroir')},
'GothicCommode_01':{'GothicCommode_01_door01':('slide',.34,'m','tiroir'),'GothicCommode_01_door02':('slide',.34,'m','tiroir'),'GothicCommode_01_door03':('slide',.34,'m','tiroir')},
'vintage_cabinet_01':{'vintage_cabinet_01_door_05':('turn',-105,'l','placard'),'vintage_cabinet_01_door_06':('turn',-105,'l','placard'),'vintage_cabinet_01_door_07':('turn',105,'l','placard'),'vintage_cabinet_01_door_02':('turn',105,'l','placard'),'vintage_cabinet_01_door_01':('turn',-100,'s','vitrine'),'vintage_cabinet_01_door_03':('turn',100,'s','vitrine'),'vintage_cabinet_01_door_04':('turn',100,'s','vitrine')},
'painted_wooden_cabinet':{'painted_wooden_cabinet_drawer_01':('slide',.26,'s','tiroir'),'painted_wooden_cabinet_drawer_02':('slide',.26,'s','tiroir'),'painted_wooden_cabinet_door_01':('turn',-105,'l','placard'),'painted_wooden_cabinet_door_02':('turn',105,'l','placard')},
'painted_wooden_cabinet_02':{'painted_wooden_cabinet_02_drawer':('slide',.28,'m','tiroir'),'painted_wooden_cabinet_02_door':('turn',105,'l','placard')},
'steel_frame_shelves_03':{'steel_frame_shelves_03_drawer_01':('slide',.40,'m','tiroir'),'steel_frame_shelves_03_drawer_02':('slide',.40,'m','tiroir'),'steel_frame_shelves_03_drawer_03':('slide',.40,'m','tiroir')},
'metal_tool_chest':{'metal_tool_chest_lid':('tip',-98,'m','coffre à outils')},
'electric_stove':{'door_top':('tip',82,'s','four'),'handle_bottom_attachment':('tip',80,'s','four')}}
CLOSED={'metal_tool_chest_lid':90}; PUSH={'painted_wooden_cabinet_drawer_01':.057}   # parts modelled open: turn needed to close them
DROP=('metal_tool_chest_hinge_chest','metal_tool_chest_hinge_lid','hinge_bottom','hinge_top')   # little arms that would stay in the air
