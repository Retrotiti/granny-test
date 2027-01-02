"""Plan of the house. Game axes: x east, y up, z south. Metres."""
Z=dict(B=0,L=1,G=2,H=3,S=4,K=5,A=6,T=7,Q=8,C=9,W=10,E=11,V=12,M=13)
ZN=['Chambre','Palier','Chambre de Mamie','Entrée','Salon','Cuisine','Garage','Salle à manger','Bibliothèque','Couloir','Salle de bain',"Chambre d'enfant",'Cave','Atelier']
Y0,YC=0.,2.75; Y1,Y1C=3.,5.6; YB,YBC=-2.9,-.25; X0,X1=0.,15.; Z0,Z1=0.,12.; SX=1.1; T=.07; SW=1.25   # SW: garage side of the wall along the cellar stairs (its other side is SX-T)
XM=4.   # wall between the hall (and the landing) and the rooms
ZM=5.9  # wall between the kitchen side and the living side, ground floor and cellar
XK=9.6  # kitchen | dining room, garage | cellar rooms
XS=10.  # living room | library, and the same upstairs
XQ,ZQ=16.6,13.4   # the library goes further than the rest of the house, to the east and to the south
ZN1,ZN2=5.2,6.7   # the corridor upstairs
# zone: rect x0,x1,z0,z1,floor,ceiling
RECT={'B':(XM,XS,ZN2,Z1,Y1,Y1C),'L':(X0,XM,Z0,Z1,Y1,Y1C),'G':(XM,XS,Z0,ZN1,Y1,Y1C),'H':(X0,XM,Z0,Z1,Y0,YC),'S':(XM,XS,ZM,Z1,Y0,YC),'K':(XM,XK,Z0,ZM,Y0,YC),'A':(X0,XK,Z0,Z1,YB,YBC),
'T':(XK,X1,Z0,ZM,Y0,YC),'Q':(XS,XQ,ZM,ZQ,Y0,YC),'C':(XM,X1,ZN1,ZN2,Y1,Y1C),'W':(XS,X1,Z0,ZN1,Y1,Y1C),'E':(XS,X1,ZN2,Z1,Y1,Y1C),'V':(XK,X1,Z0,ZM,YB,YBC),'M':(XK,X1,ZM,Z1,YB,YBC)}
DW,DH=.98,2.06
# doors: id, axis of the wall ('x' = wall at constant x), wall coord, centre along wall, floor y, zone a, zone b, hinge side, open direction
DOORS=[('D1','x',XM,9.4,Y0,'H','S',1,1),('D2','x',XM,1.6,Y0,'H','K',-1,1),('D3','z',ZM,8.6,Y0,'K','S',1,1),('D4','z',ZN2,7.4,Y1,'C','B',-1,1),('D5','z',ZN1,7.9,Y1,'G','C',1,-1),('D6','x',XS,3.5,Y1,'G','W',1,1),('D7','z',2.4,.56,Y0,'H','A',-1,-1),
('D8','x',XM,5.95,Y1,'L','C',-1,-1),('D9','z',ZN1,12.6,Y1,'W','C',1,-1),('D10','z',ZN2,12.2,Y1,'C','E',-1,1),('D11','x',XS,10.6,Y1,'B','E',1,1),('D12','x',XK,3.6,Y0,'K','T',1,1),('D13','x',XS,7.4,Y0,'S','Q',-1,1),('D14','z',ZM,13.6,Y0,'T','Q',1,1),
('D15','x',XK,2.2,YB,'A','V',-1,1),('D16','x',XK,9.9,YB,'A','M',-1,1),('D17','z',ZM,13.4,YB,'V','M',1,1)]
WW,WH,WS=1.2,1.5,.85
# windows: zone, axis, wall, centre, floor y, boards, height of the sill, width, height
WINDOWS=[('S','z',Z1,6.85,Y0,0),('Q','z',ZQ,13.3,Y0,0),('Q','x',XQ,9.75,Y0,2),('T','x',X1,2.9,Y0,0),('T','z',Z0,11.3,Y0,3),('K','z',Z0,8.45,Y0,0,1.12,1.2,1.15),('B','z',Z1,7.,Y1,0),('E','z',Z1,12.6,Y1,0),('E','x',X1,9.3,Y1,3),('G','z',Z0,9.05,Y1,0),('W','x',X1,2.4,Y1,0,1.2,1.1,1.05),('L','z',Z1,2.3,Y1,0),('C','x',X1,5.95,Y1,0,.8,.84,1.5)]
WINDOWS=[w if len(w)>6 else (*w,WS,WW,WH) for w in WINDOWS]
side=lambda z,ax,c:-1 if abs(RECT[z][1 if ax=='x' else 3]-c)<.01 else 1   # which way the inner face of a wall looks, seen from zone z
# lamps: zone: light position
LAMPS={'B':(7.,Y1C-.62,9.4),'L':(2.45,Y1C-.62,7.),'G':(7.,Y1C-.62,2.9),'H':(2.45,YC-.62,7.2),'S':(7.,YC-.66,9.),'K':(6.7,YC-.62,3.),'A':(4.2,YBC-.75,6.),'T':(12.5,YC-.66,2.9),'Q':(13.3,YC-.62,9.7),'C':(9.5,Y1C-.62,5.95),'W':(12.5,Y1C-.62,2.7),'E':(12.5,Y1C-.62,9.3),'V':(12.2,YBC-.62,3.),'M':(12.3,YBC-.75,9.)}
# lamps calculated together: two neighbour rooms are never in the same group
GROUPS=[('H','T','G','B','V'),('S','L','W','E','A'),('K','Q','C','M')]
# second light of each room: x,y,z, radius (lamps, hearth, stove, candles)
SEC={'K':(5.84,Y0+.985,.565,.05),'B':(8.35,Y1+1.06,7.15,.03),'S':(6.2,Y0+.42,ZM+.32,.12),'A':(2.15,YB+1.02,.75,.13),'G':(6.02,Y1+1.62,4.8,.03),'H':(3.62,Y0+1.33,5.18,.03),'L':(.42,Y1+1.29,8.,.03),'T':(12.5,Y0+1.24,2.9,.03),'Q':(13.32,Y0+1.06,10.8,.03),'C':(9.55,Y1+1.24,5.47,.03),'W':(11.5,Y1+1.615,4.82,.03),'E':(14.55,Y1+1.06,7.62,.03),'V':(11.75,YB+1.31,.52,.03),'M':(13.62,YB+.50,8.1,.06)}
# more small flames of the same rooms (they go in the calculated light only)
SEC2=[('H',3.55,Y0+1.23,.5,.03),('L',1.12,Y1+1.24,.36,.03)]
SECC={'K':(1,.45,.14,.55),'B':(1,.55,.2,1.5),'S':(1,.42,.12,5.5),'A':(1,.36,.09,3.4),'G':(1,.58,.24,1.3),'H':(1,.57,.24,1.1),'L':(1,.57,.24,1.1),'T':(1,.57,.24,1.5),'Q':(1,.66,.34,1.7),'C':(1,.57,.24,.9),'W':(1,.57,.24,1.1),'E':(1,.55,.2,1.3),'V':(1,.57,.24,1.3),'M':(1,.36,.09,2.2)}
# colour and strength of the lamps
LAMPC={'B':(1,.70,.40,5.2),'L':(1,.76,.47,8.0),'G':(1,.56,.38,5.4),'H':(1,.69,.38,9.4),'S':(1,.73,.45,6.8),'K':(.74,.93,1,5.4),'A':(1,.80,.56,9.0),'T':(1,.62,.34,5.2),'Q':(1,.66,.36,5.4),'C':(1,.74,.50,7.6),'W':(.70,.95,.92,4.4),'E':(.98,.70,.56,4.4),'V':(1,.62,.32,4.2),'M':(.86,1,.72,5.6)}
# switches: zone: x, z, direction it faces (degrees), floor
SWITCH={'B':(8.07,ZN2+.075,0,Y1),'L':(XM-.075,6.62,-90,Y1),'G':(7.24,ZN1-.075,180,Y1),'H':(XM-.075,8.72,-90,Y0),'S':(XM+.075,8.72,90,Y0),'K':(XM+.075,2.35,90,Y0),'A':(.075,7.25,90,YB),'T':(XK+.075,2.94,90,Y0),'Q':(XS+.075,8.06,90,Y0),'C':(XM+.075,6.58,90,Y1),'W':(11.94,ZN1-.075,180,Y1),'E':(12.86,ZN2+.075,0,Y1),'V':(XK+.075,2.86,90,YB),'M':(XK+.075,10.56,90,YB)}
# props: model, zone, x,y,z, rotY deg, scale, collider ('b' box / None), extra
CAN={'only':'brass_candleholder_02','sec':1}
P=[
# start bedroom
('old_bed_frame','B',9.25,Y1,7.85,180,1,'b',{}),('painted_wooden_nightstand','B',8.35,Y1,7.08,0,1,'b',{}),('vintage_oil_lamp','B',8.35,Y1+.62,7.1,0,.72,None,{'sec':1}),('alarm_clock_01','B',8.18,Y1+.62,7.25,20,1,None,{}),
('GothicCabinet_01','B',4.52,Y1,9.5,90,.93,'b',{'closed':1}),('gallinera_table','B',4.36,Y1,7.55,90,1.05,'b',{}),('brass_vase_03','B',4.33,Y1+.515,7.3,0,1.3,None,{}),('painted_wooden_chair_01','B',4.65,Y1,11.35,50,1,'b',{}),('vintage_suitcase','B',9.25,Y1,11.55,172,.8,'b',{}),('painted_wooden_bench','B',9.66,Y1,9.25,-90,.92,'b',{}),
('hanging_picture_frame_03','B',9.3,Y1+1.75,ZN2+T+.005,0,1,None,{}),('fancy_picture_frame_01','B',XM+T+.005,Y1+1.6,7.55,90,1,None,{}),
# landing
('vintage_grandfather_clock_01','L',3.72,Y1,4.15,-90,1,'b',{}),('ClassicConsole_01','L',.38,Y1,7.9,90,.85,'b',{}),('antique_ceramic_vase_01','L',.36,Y1+.81,8.3,0,.8,None,{}),('brass_candleholders','L',.42,Y1+.81,7.98,90,.55,None,CAN),
('treasure_chest','L',2.1,Y1,.48,0,1.35,'b',{}),('hanging_picture_frame_03','L',T+.005,Y1+1.65,7.6,90,1.2,None,{}),('fancy_picture_frame_02','L',XM-T-.005,Y1+1.6,2.5,-90,.9,None,{}),('painted_wooden_bench','L',3.69,Y1,9.3,-90,1,'b',{}),('hanging_picture_frame_03','L',XM-T-.005,Y1+1.7,9.3,-90,1.1,None,{}),
('side_table_tall_01','L',1.12,Y1,.36,0,1.05,'b',{}),('vintage_oil_lamp','L',1.12,Y1+.80,.36,0,.72,None,{'sec':1}),('gothic_statue','L',1.05,Y1,10.9,150,.86,'b',{}),('side_table_tall_01','L',3.74,Y1,11.72,0,1.05,'b',{}),('ceramic_vase_02','L',3.74,Y1+.80,11.72,0,1,None,{}),('chinese_screen_panels','L',3.3,Y1,.55,20,1,'b',{}),
# grandmother's room
('GothicBed_01','G',7.35,Y1,1.2,0,1.0,'b',{}),('GothicCommode_01','G',5.6,Y1,4.8,180,.95,'b',{}),('ornate_mirror_01','G',5.5,Y1+1.78,ZN1-T-.005,180,1.1,None,{}),('spinning_wheel_01','G',9.25,Y1,4.6,200,1,'b',{}),('GothicCabinet_01','G',4.52,Y1,2.55,90,.9,'b',{'closed':1}),
('brass_candleholders','G',6.02,Y1+1.15,4.82,180,.55,None,CAN),('fancy_picture_frame_01','G',XM+T+.005,Y1+1.65,4.3,90,1.1,None,{}),('marble_bust_01','G',5.15,Y1+1.15,4.83,160,.75,None,{}),('GreenChair_01','G',9.25,Y1,1.15,-130,1,'b',{}),
# corridor
('wheelchair_01','C',14.25,Y1,5.95,-82,.95,'b',{}),('side_table_tall_01','C',9.55,Y1,5.47,0,1,'b',{}),('brass_candleholders','C',9.55,Y1+.765,5.47,0,.55,None,CAN),('fancy_picture_frame_02','C',10.9,Y1+1.6,ZN1+T+.005,0,.9,None,{}),('hanging_picture_frame_03','C',5.7,Y1+1.65,ZN1+T+.005,0,1,None,{}),('hanging_picture_frame_03','C',9.6,Y1+1.65,ZN2-T-.005,180,1,None,{}),('fancy_picture_frame_01','C',14.,Y1+1.6,ZN1+T+.005,0,.9,None,{}),
# bathroom (tub, basin and toilet are built in house.py)
('ornate_mirror_01','W',12.2,Y1+1.66,T+.04,0,1.15,None,{}),('painted_wooden_cabinet_02','W',11.2,Y1,4.76,180,.98,'b',{}),('brass_candleholders','W',11.5,Y1+1.145,4.82,180,.55,None,CAN),('medical_box','W',11.0,Y1+1.147,4.80,170,.85,None,{}),('wooden_stool_01','W',13.35,Y1,1.15,20,1,'b',{}),
('wicker_basket_02','W',14.45,Y1,4.65,-40,1.9,'b',{}),('plunger','W',10.28,Y1,1.05,0,1,None,{}),('vintage_crutches_01','W',10.24,Y1,4.75,95,1,'b',{}),('rubber_duck_toy','W',14.32,Y1+.192,2.85,-60,.42,None,{}),('wooden_bucket_01','W',13.55,Y1,3.75,0,.9,'b',{}),
# child's room
('vintage_day_bed','E',14.48,Y1,9.3,-90,1,'b',{}),('painted_wooden_nightstand','E',14.6,Y1,7.62,-90,1,'b',{}),('vintage_oil_lamp','E',14.58,Y1+.62,7.62,0,.72,None,{'sec':1}),('painted_wooden_shelves','E',XS+T+.01,Y1,8.2,90,1.1,'b',{}),('carved_wooden_elephant','E',10.28,Y1+.813,8.22,70,2.2,None,{}),('Ukulele_01','E',10.24,Y1+.02,8.85,80,1.1,None,{}),
('small_wooden_table_01','E',12.3,Y1,9.9,8,.95,'b',{'tint':(.9,.7,.6)}),('tea_set_01','E',12.3,Y1+.505,9.9,20,.6,None,{}),('painted_wooden_chair_02','E',12.45,Y1,9.25,5,.60,'b',{}),('painted_wooden_chair_02','E',12.1,Y1,10.55,188,.60,'b',{}),('dirty_football','E',13.5,Y1,10.9,40,.9,None,{}),('wooden_crate_01','E',10.55,Y1,7.25,90,1,'b',{}),('CheeseBox_01','E',14.35,Y1+.62,7.45,30,1,None,{}),
# hall
('ClassicConsole_01','H',3.65,Y0,5.5,-90,.9,'b',{}),('marble_bust_01','H',3.68,Y0+.855,5.85,-95,1,None,{}),('brass_candleholders','H',3.62,Y0+.855,5.2,-90,.55,None,CAN),('vintage_telephone_wall_clock','H',XM-T-.005,Y0+1.42,6.35,-90,1,None,{}),('GothicCabinet_01','H',3.48,Y0,3.6,-90,.9,'b',{'closed':1}),
('fancy_picture_frame_02','H',T+.01,Y0+1.65,7.7,90,1,None,{}),('fancy_picture_frame_01','H',T+.01,Y0+1.65,9.5,90,1.1,None,{}),('hanging_picture_frame_03','H',XM-T-.005,Y0+1.65,11.1,-90,1.1,None,{}),('wooden_broom','H',1.3,Y0+.13,.28,15,1,None,{}),('wooden_crate_01','H',.5,Y0,11.5,90,1,'b',{}),('painted_wooden_bench','H',.33,Y0,9.5,90,1,'b',{'tint':(.7,.7,.7)}),('barrel_03','H',3.55,Y0,.5,0,.85,'b',{'tint':(.55,.5,.45)}),('vintage_oil_lamp','H',3.55,Y0+.765,.5,0,.72,None,{'sec':1}),
# living room
('Sofa_01','S',6.2,Y0,9.,180,1.12,'b',{}),('CoffeeTable_01','S',6.2,Y0,7.85,0,.72,'b',{'tint':(.50,.34,.24)}),('ArmChair_01','S',4.75,Y0,7.15,115,1.02,'b',{}),('ArmChair_01','S',7.75,Y0,7.5,-105,1.02,'b',{}),('wooden_bookshelf_worn','S',5.0,Y0,11.62,180,1,'b',{}),
('vintage_cabinet_01','S',8.9,Y0,11.55,180,1,'b',{}),('painted_wooden_stool','S',9.55,Y0,9.5,-90,1.15,'b',{}),('Television_01','S',9.57,Y0+.667,9.5,-90,1,None,{}),('mantel_clock_01','S',5.9,Y0+1.17,ZM+.26,0,1.1,None,{}),('brass_vase_01','S',6.75,Y0+1.17,ZM+.26,0,.55,None,{}),
('fancy_picture_frame_02','S',6.2,Y0+1.95,ZM+T+.005,0,1.1,None,{}),('hanging_picture_frame_03','S',XM+T+.005,Y0+1.6,11.,90,1.1,None,{}),('side_table_tall_01','S',4.3,Y0,6.2,0,1.05,'b',{}),('horse_head','S',4.3,Y0+.80,6.2,60,1,None,{}),
# dining room (the long table, its cloth and the plates are built in house.py)
('WoodenChair_01','T',14.42,Y0,2.9,-90,.92,'b',{}),('painted_wooden_chair_02','T',11.45,Y0,1.95,4,.9,'b',{'tint':(.55,.5,.46)}),('painted_wooden_chair_02','T',13.55,Y0,1.98,-6,.9,'b',{'tint':(.55,.5,.46)}),('painted_wooden_chair_02','T',11.4,Y0,3.86,176,.9,'b',{'tint':(.55,.5,.46)}),('painted_wooden_chair_02','T',12.5,Y0,3.88,186,.9,'b',{'tint':(.55,.5,.46)}),('painted_wooden_chair_02','T',13.42,Y0,4.02,206,.9,'b',{'tint':(.55,.5,.46)}),
('WoodenTable_03','T',13.3,Y0,.40,0,1.05,'b',{}),('bull_head','T',13.3,Y0+.87,.33,0,1,None,{}),('brass_candleholders','T',12.5,Y0+.785,2.9,0,.55,None,CAN),('brass_goblets','T',13.75,Y0+.785,2.9,90,.62,None,{}),('carrot_cake','T',11.9,Y0+.80,2.9,0,1.25,None,{'tint':(.50,.46,.36)}),('ceramic_pot','T',13.15,Y0+.785,2.95,30,.62,None,{}),
('chinese_screen_panels','T',10.35,Y0,.62,35,1,'b',{}),('fancy_picture_frame_02','T',11.7,Y0+1.65,ZM-T-.005,180,1.2,None,{}),('wooden_bookshelf_worn','T',10.45,Y0,5.52,180,.95,'b',{}),('gallinera_table','T',14.6,Y0,5.0,-90,1.1,'b',{}),('brass_vase_03','T',14.62,Y0+.54,5.15,0,1.4,None,{}),
# library
('wooden_bookshelf_worn','Q',10.38,Y0,9.35,90,1,'b',{}),('wooden_bookshelf_worn','Q',10.38,Y0,10.75,90,1,'b',{}),('wooden_bookshelf_worn','Q',10.38,Y0,12.15,90,1,'b',{}),('wooden_bookshelf_worn','Q',11.9,Y0,6.28,0,1,'b',{}),('wooden_bookshelf_worn','Q',15.65,Y0,6.28,0,1,'b',{}),('wooden_bookshelf_worn','Q',16.22,Y0,7.75,-90,1,'b',{}),('wooden_bookshelf_worn','Q',12.45,Y0,8.1,180,1,'b',{}),
('round_wooden_table_01','Q',13.5,Y0,10.85,0,.76,'b',{}),('industrial_pipe_lamp','Q',13.35,Y0+.765,10.75,-120,1,None,{'sec':1}),('vintage_microscope','Q',13.72,Y0+.765,11.02,200,.9,None,{}),('GreenChair_01','Q',14.25,Y0,10.3,-115,1,'b',{}),('ArmChair_01','Q',12.45,Y0,11.8,140,1,'b',{}),('vintage_wooden_drawer_01','Q',16.10,Y0,11.6,-90,.78,'b',{}),('horse_head','Q',16.2,Y0+.855,11.9,-110,.9,None,{}),('gothic_statue','Q',16.05,Y0,12.9,225,.86,'b',{}),
# kitchen
('electric_stove','K',5.95,Y0,.42,0,1.1,'b',{}),('painted_wooden_cabinet','K',6.95,Y0,.40,0,.95,'b',{}),('painted_wooden_cabinet_02','K',5.0,Y0,5.46,180,.98,'b',{}),('dining_table','K',6.7,Y0,3.3,0,.92,'b',{}),
('painted_wooden_chair_01','K',5.9,Y0,4.36,175,1,'b',{}),('painted_wooden_chair_01','K',7.45,Y0,2.3,10,1,'b',{}),('painted_wooden_chair_01','K',5.2,Y0,3.1,80,1,'b',{}),('brass_pot_01','K',7.2,Y0+1.125,.42,0,1,None,{}),('pot_enamel_01','K',5.84,Y0+.999,.565,30,1,None,{}),
('vintage_electric_kettle','K',6.68,Y0+1.125,.4,40,.9,None,{}),('tea_set_01','K',6.65,Y0+.80,3.23,15,.8,None,{}),('brass_pan_01','K',7.05,Y0+1.72,.10,0,1,None,{'hang':1}),('wooden_bucket_01','K',4.4,Y0,4.2,0,1,'b',{}),('worn_metal_rack','K',6.9,Y0,5.5,180,.95,'b',{}),('ceramic_pot','K',6.75,Y0+.876,5.52,160,.8,None,{}),('metal_jug','K',9.33,Y0,5.62,0,1.5,'b',{}),('wicker_basket_01','K',6.9,Y0+.418,5.5,10,1.2,None,{}),
# garage
('covered_car','A',6.7,YB,8.75,0,1,'b',{}),('barrel_stove','A',2.15,YB,.75,0,1,'b',{}),('worn_metal_rack','A',9.2,YB,6.3,-90,1,'b',{}),('steel_frame_shelves_03','A',1.58,YB,3.6,90,.85,'b',{}),('metal_tool_chest','A',3.9,YB+.34,11.55,180,1,None,{}),('wooden_crate_01','A',3.9,YB,11.55,180,1,'b',{}),
('Barrel_01','A',9.15,YB,.5,20,1,'b',{}),('barrel_03','A',8.4,YB,.5,0,1,'b',{}),('old_tyre','A',9.05,YB+.08,11.45,0,1,'b',{'flat':1}),('old_tyre','A',9.03,YB+.24,11.47,30,1,None,{'flat':1}),('old_tyre','A',9.07,YB+.40,11.45,80,1,None,{'flat':1}),
('wooden_ladder','A',2.3,YB,11.2,25,1.15,'b',{}),('wooden_crate_02','A',3.4,YB,.75,90,1,'b',{}),('cardboard_box_01','A',3.25,YB+.45,.7,70,1,None,{}),('cardboard_box_01','A',6.6,YB,.6,15,1.1,'b',{}),('power_box_01','A',XK-T-.05,YB+1.5,3.5,-90,1,None,{}),('wooden_bucket_01','A',1.5,YB,5.6,0,1,'b',{}),
('hand_truck','A',9.1,YB,4.55,-80,1,'b',{}),('cement_bag','A',7.55,YB,.55,80,1,'b',{}),('cement_bag','A',7.5,YB+.175,.58,95,1,None,{}),('rusted_wheel_rim_01','A',8.42,YB+.08,11.55,0,1.3,None,{'flat':1}),
# wine cellar
('wine_barrel_01','V',10.35,YB,.52,0,1,'b',{}),('wine_barrel_01','V',11.75,YB,.5,40,1,'b',{}),('brass_candleholders','V',11.75,YB+.838,.52,0,.55,None,CAN),('wine_barrel_01','V',14.9,YB+.37,1.0,-90,1,'b',{'flat':1}),('wine_barrel_01','V',14.9,YB+.37,1.78,-90,1,'b',{'flat':1}),('wine_barrel_01','V',14.9,YB+.37,2.56,-90,1,'b',{'flat':1}),('wine_barrel_01','V',14.9,YB+1.03,1.39,-90,1,None,{'flat':1}),('wine_barrel_01','V',14.9,YB+1.03,2.17,-90,1,None,{'flat':1}),
('wine_barrel_01','V',14.35,YB,4.95,20,1.28,'b',{}),('worn_metal_rack','V',13.15,YB,.42,0,1,'b',{}),('wooden_crate_01','V',10.15,YB+.005,5.35,0,1,'b',{}),('wooden_crate_02','V',10.95,YB+.012,5.45,90,1,'b',{}),('metal_jug','V',11.1,YB,.38,0,1.6,None,{}),('rusted_spade_01','V',12.3,YB+.50,5.69,0,1,None,{'lean':10}),
# workshop
('BarberShopChair_01','M',12.3,YB,8.85,205,1,'b',{}),('tool_cart','M',14.5,YB,10.1,-90,.95,'b',{}),('medical_box','M',14.5,YB+.854,10.0,-80,.9,None,{}),('scandinavian_masonry_heater','M',14.35,YB,8.2,-90,.9,'b',{}),('steel_frame_shelves_03','M',10.02,YB,7.3,90,.85,'b',{}),('bench_vice_01','M',11.75,YB+.97,11.55,180,1,None,{}),('old_drill_press','M',13.25,YB+.88,11.6,180,.8,None,{}),('metal_toolbox','M',12.45,YB+.88,11.62,170,1,None,{}),
('handsaw_wood','M',11.9,YB+1.55,Z1-T-.02,90,.85,None,{}),('wooden_hammer_01','M',12.1,YB+.89,11.4,40,1,None,{'flat':1}),('wooden_axe_02','M',12.95,YB+1.55,Z1-T-.03,90,1,None,{}),('old_tyre','M',10.1,YB+.08,11.5,0,1,'b',{'flat':1}),('vintage_suitcase','M',11.65,YB,6.2,10,.8,'b',{}),
]
# long table of the dining room: x0,x1,z0,z1,height
TABLE=(11.0,14.0,2.36,3.44,.78); TUB=(14.36,2.4,.78,1.68); BENCH=(11.2,13.8,11.28,11.9,.88)
# other solid things: zone, x0,x1, height from, to, z0,z1, flags (w = like a wall, u = one can be under it)
EXTRA=[('K',4.62,5.38,0,2.75,0,.62,'w'),('S',5.42,6.98,0,1.2,ZM+T,ZM+.38,''),('K',7.5,9.53,0,.92,.07,.64,''),('T',TABLE[0],TABLE[1],0,TABLE[4],TABLE[2],TABLE[3],'u'),('W',TUB[0]-TUB[2]/2,TUB[0]+TUB[2]/2,Y1,Y1+.62,TUB[1]-TUB[3]/2,TUB[1]+TUB[3]/2,''),('W',11.9,12.5,Y1,Y1+.84,.07,.55,''),('W',10.42,10.86,Y1,Y1+.80,.07,.78,''),('W',13.58,14.44,Y1,Y1+.74,.07,.24,''),('M',BENCH[0],BENCH[1],YB,YB+BENCH[4],BENCH[2],BENCH[3],'')]
# places where things can be found: id, zone, x,y,z, label. Always on a piece of furniture, a shelf or a crate: only the can of petrol (s18) stands on a floor, the one of the garage. What may be where: PLACE in main.js
SPOTS=[('s0','B',9.66,Y1+.62,9.3,'banc'),('s1','B',4.36,Y1+.53,7.72,'petite table'),('s2','L',.42,Y1+.82,7.6,'console'),('s3','L',3.69,Y1+.67,9.3,'banc du palier'),('s4','G',5.62,Y1+1.16,4.8,'commode'),('s5','G',7.4,Y1+.455,1.6,'lit de Mamie'),('s6','G',9.25,Y1+.475,1.15,'fauteuil de Mamie'),
('s7','H',3.65,Y0+.87,5.5,'console'),('s8','H',.55,Y0+.36,11.45,'caisse'),('s9','S',6.2,Y0+.39,7.85,'table basse'),('s10','S',6.35,Y0+1.18,ZM+.28,'cheminée'),('s11','S',6.2,Y0+.44,8.95,'canapé'),('s12','K',7.25,Y0+.775,3.53,'table'),('s13','K',9.02,Y0+.925,.38,'évier'),('s14','K',5.0,Y0+1.15,5.35,'vaisselier'),
('s15','A',3.35,YB+.47,.95,'caisse'),('s16','A',1.6,YB+.93,3.3,'étagère'),('s17','A',9.15,YB+.95,6.2,'étagère'),('s18','A',4.75,YB+.02,11.55,'sol du garage'),
('s20','T',11.35,Y0+.80,2.7,'bout de la table'),('s21','T',12.9,Y0+.89,.45,'buffet'),('s22','T',14.6,Y0+.55,4.85,'petit meuble'),('s23','Q',13.55,Y0+.78,10.55,'table de lecture'),('s24','Q',16.1,Y0+.86,11.35,'commode'),('s25','Q',10.45,Y0+.975,9.75,'rayon de la bibliothèque'),
('s26','C',14.2,Y1+.55,5.95,'fauteuil roulant'),('s28','W',10.64,Y1+.825,.16,"réservoir d'eau"),('s29','W',11.35,Y1+1.16,4.6,'meuble de la salle de bain'),('s30','E',12.55,Y1+.52,9.95,'petite table'),('s31','E',10.55,Y1+.35,7.25,'caisse à jouets'),('s32','E',14.5,Y1+.53,8.95,'petit lit'),
('s33','V',10.3,YB+.85,.55,'tonneau'),('s34','V',12.9,YB+.93,.45,'casier'),('s35','V',10.15,YB+.36,5.3,'caisse'),('s36','M',12.85,YB+.89,11.45,'établi'),('s37','M',14.5,YB+.865,10.45,'servante'),('s38','M',10.02,YB+.935,6.7,"étagère de l'atelier"),
('s39','A',9.2,YB+.44,6.3,"bas de l'étagère"),('s41','M',10.02,YB+.57,6.7,"bas de l'étagère"),('s42','K',7.1,Y0+.89,5.5,'étagère de la cuisine'),('s43','S',5.0,Y0+.975,11.6,'rayon de la bibliothèque'),('s44','T',10.45,Y0+1.225,5.5,'étagère à vaisselle'),('s45','E',10.28,Y1+.825,8.05,'étagère à jouets')]
# hiding places: id, zone, label, stand point, eye, view, where the button appears (default: the eye)
# The eye looks towards the stand point, never into the furniture. view: k = what is in front of the eyes (sol: nothing, porte: two doors ajar, couvercle: under a lid,
# planche: the side of the bed above the eyes), lim = how far the head turns (rad, left is negative, none: all the way round), ring = the eye goes round the furniture as the head turns (centre x z, half width, half length south, north)
HIDES=[('h1','B','Sous le lit',(8.45,Y1,8.2),(9.02,Y1+.24,7.95),dict(k='sol')),('h2','B',"Dans l'armoire",(5.5,Y1,9.5),(5.07,Y1+1.28,9.5),dict(k='porte',lim=(-.88,.88)),(4.67,Y1+1.45,9.5)),
('h3','L','Dans le coffre',(2.1,Y1,1.25),(2.1,Y1+.68,.9),dict(k='couvercle',lim=(-.9,.9)),(2.1,Y1+.62,.5)),('h4','G','Sous le lit de Mamie',(6.25,Y1,1.5),(6.64,Y1+.2,1.5),dict(k='planche',ring=(7.38,1.2,.76,1.06,1.06),lim=(-.5,3.64)),(7.1,Y1+.2,1.5)),
('h5','H',"Dans l'armoire",(2.6,Y0,3.6),(2.92,Y0+1.28,3.6),dict(k='porte',lim=(-.88,.88)),(3.45,Y0+1.4,3.6)),('h6','K','Sous la table',(6.7,Y0,2.28),(6.7,Y0+.42,3.1),dict(k='sol'),(6.7,Y0+.66,2.93)),
('h7','A','Dans la voiture',(5.45,YB,9.45),(6.40,YB+1.10,8.80),dict(k='sol'),(5.95,YB+.85,9.45)),('h8','T','Sous la grande table',(12.5,Y0,1.85),(12.5,Y0+.28,2.75),dict(k='sol'),(12.5,Y0+.62,2.45)),
('h9','W','Dans la baignoire',(13.6,Y1,2.5),(14.32,Y1+.80,2.0),dict(k='sol'),(14.05,Y1+.6,2.3)),('h10','E','Sous le petit lit',(13.6,Y1,9.3),(14.27,Y1+.17,9.3),dict(k='sol'),(14.2,Y1+.3,9.3)),
('h11','V','Dans le grand tonneau',(13.35,YB,4.75),(13.84,YB+1.04,4.85),dict(k='couvercle',lim=(-1.,1.)),(14.35,YB+1.0,4.95))]
SPAWNS=[('G',5.7,Y1,3.5),('S',8.6,Y0,8.3),('K',5.4,Y0,1.9),('A',4.4,YB,7.6),('H',2.4,Y0,1.2),('T',10.5,Y0,2.0),('Q',11.4,Y0,8.),('V',12.,YB,2.6),('M',11.2,YB,8.6),('W',11.8,Y1,2.6)]
PATROL=[('B',7.2,Y1,9.9),('B',5.9,Y1,8.2),('L',2.3,Y1,8.6),('L',2.3,Y1,1.8),('L',2.5,Y1,11.),('G',5.8,Y1,2.2),('G',8.5,Y1,3.3),('H',2.3,Y0,10.6),('H',2.3,Y0,1.2),('H',2.2,Y0,5.2),('S',4.9,Y0,8.5),('S',8.6,Y0,8.7),('S',7.0,Y0,10.6),('K',5.4,Y0,1.9),('K',8.6,Y0,1.5),('K',8.6,Y0,4.6),('A',3.9,YB,9.6),('A',3.6,YB,2.2),('A',8.3,YB,3.4),
('T',10.4,Y0,2.4),('T',12.5,Y0,4.85),('T',12.4,Y0,1.2),('Q',11.4,Y0,7.3),('Q',11.8,Y0,9.7),('Q',14.2,Y0,9.0),('Q',15.2,Y0,11.5),('C',5.6,Y1,5.95),('C',12.9,Y1,5.95),('W',12.6,Y1,3.5),('W',11.6,Y1,1.6),('E',11.4,Y1,8.9),('E',13.4,Y1,8.2),('E',11.4,Y1,11.2),('V',11.2,YB,2.3),('V',13.0,YB,3.6),('M',11.0,YB,8.4),('M',13.0,YB,10.3),('M',12.6,YB,7.1)]
CREAKS=[(6.4,Y1,10.4,.55),(2.3,Y1,6.0,.5),(1.9,Y1,2.0,.5),(5.9,Y1,3.1,.55),(2.3,Y0,8.1,.5),(8.5,Y0,9.4,.55),(4.9,Y0,8.2,.5),(8.6,Y1,5.95,.5),(11.6,Y1,5.95,.5),(13.2,Y1,8.6,.5),(10.6,Y0,4.4,.5),(11.3,Y0,8.4,.5)]
CHUTE=dict(x=5.0,z=.07,y=Y1+.55,out=(5.0,YB,1.1),box=(4.62,5.38,0,.62))
STAIRS=dict(up=(T,SX,6.6,Y0,2.4,Y1),down=(T,SX,2.4,Y0,6.6,YB)); HOLE1=(0,SX,2.4,5.5)
FRONT=dict(x=2.45,z=Z1,w=1.05,h=2.12); GDOOR=dict(x=6.7,z=Z1,w=3.2,h=2.2)
START=(8.35,Y1,8.7,.45)
# things that live in the game itself: rocking chair, clock, television, car, tubes of the kitchen
LIVE=dict(rock=('E',14.05,Y1,11.15,-2.45),clock=(3.7,Y1+1.6,4.15),tv=(9.35,Y0+.93,9.5),car=dict(x=5.95,y=YB,batt=7.255,start=8.72,fuel=10.615),tube=(6.7,Y0+2.116,3.0),title=dict(her=(2.02,0,3.3),eye=(1.52,0,4.80)))
# lamp fixtures: model, zone, x,y,z, rot, scale
FIX=[('Chandelier_02','G',7.,Y1C-.88,2.9,0,.96),('Chandelier_03','H',2.45,YC,7.2,0,.72),('Chandelier_01','S',7.,YC,9.,0,1.0),('caged_hanging_light','K',6.7,YC,3.,0,.86),('hanging_industrial_lamp','A',4.2,YBC+.02,6.,0,.62),('lantern_chandelier_01','T',12.5,YC,2.9,0,.95),('hanging_industrial_lamp','M',12.3,YBC+.02,9.,0,.62)]
BULBS=[('B',7.,Y1C,9.4),('L',2.45,Y1C,7.),('Q',13.3,YC,9.7),('C',9.5,Y1C,5.95),('W',12.5,Y1C,2.7),('E',12.5,Y1C,9.3),('V',12.2,YBC,3.)]
# furniture that opens. model: {part of the model: (kind, how far, what can fit inside, name)}
# slide = drawer (metres), turn = door (degrees around its hinge), tip = lid or oven door (degrees around its lower or back edge)
MOVE={'painted_wooden_nightstand':{'painted_wooden_nightstand_drawer':('slide',.25,'s','tiroir')},
'GothicCommode_01':{'GothicCommode_01_door01':('slide',.34,'m','tiroir'),'GothicCommode_01_door02':('slide',.34,'m','tiroir'),'GothicCommode_01_door03':('slide',.34,'m','tiroir')},
'vintage_cabinet_01':{'vintage_cabinet_01_door_05':('turn',-105,'l','placard'),'vintage_cabinet_01_door_06':('turn',-105,'l','placard'),'vintage_cabinet_01_door_07':('turn',105,'l','placard'),'vintage_cabinet_01_door_02':('turn',105,'l','placard'),'vintage_cabinet_01_door_01':('turn',-100,'s','vitrine'),'vintage_cabinet_01_door_03':('turn',100,'s','vitrine'),'vintage_cabinet_01_door_04':('turn',100,'s','vitrine')},
'painted_wooden_cabinet':{'painted_wooden_cabinet_drawer_01':('slide',.26,'s','tiroir'),'painted_wooden_cabinet_drawer_02':('slide',.26,'s','tiroir'),'painted_wooden_cabinet_door_01':('turn',-105,'l','placard'),'painted_wooden_cabinet_door_02':('turn',105,'l','placard')},
'painted_wooden_cabinet_02':{'painted_wooden_cabinet_02_drawer':('slide',.28,'m','tiroir'),'painted_wooden_cabinet_02_door':('turn',105,'l','placard')},
'steel_frame_shelves_03':{'steel_frame_shelves_03_drawer_01':('slide',.40,'m','tiroir'),'steel_frame_shelves_03_drawer_02':('slide',.40,'m','tiroir'),'steel_frame_shelves_03_drawer_03':('slide',.40,'m','tiroir')},
'metal_tool_chest':{'metal_tool_chest_lid':('tip',-98,'m','coffre à outils')},
'gallinera_table':{'gallinera_table_door_a':('turn',-105,'l','placard')},
'vintage_wooden_drawer_01':{f'vintage_wooden_drawer_01_drawer0{k}':('slide',.34,'m','tiroir') for k in range(1,7)},
'WoodenTable_03':{**{f'WoodenTable_03_drawer0{k}':('slide',.26,'m','tiroir') for k in range(1,5)},'WoodenTable_03_door':('turn',-105,'l','placard')},
'electric_stove':{'door_top':('tip',82,'s','four'),'handle_bottom_attachment':('tip',80,'s','four')}}
CLOSED={'metal_tool_chest_lid':90}; PUSH={'painted_wooden_cabinet_drawer_01':.057,**{f'vintage_wooden_drawer_01_drawer0{k}':v for k,v in((2,.03),(3,.10),(4,.04),(6,.04))}}   # parts modelled open: turn needed to close them
DROP=('metal_tool_chest_hinge_chest','metal_tool_chest_hinge_lid','hinge_bottom','hinge_top')   # little arms that would stay in the air
# size of the light pictures of the largest rooms (1024 for the others)
LMN=dict(A=1536,H=1280,L=1280)
