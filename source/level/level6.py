import objects,map_tools,crate,npc,item,sys,os,_loc,status,danger
sys.path.append(os.path.join(os.path.dirname(__file__),'..'))
from ursina import Entity,color

ccw=color.white
mt=map_tools

st=status
dg=danger
o=objects
LC=_loc
c=crate
n=npc
U=-3

SKULL_PTF=True

def map_setting():
	LC.FOG_L_COLOR=color.orange
	LC.FOG_B_COLOR=color.rgb32(120,160,160)
	LC.SKY_BG_COLOR=color.orange
	LC.AMB_M_COLOR=color.rgb32(190,190,190)
	LC.LV_DST=(15,20)
	LC.BN_DST=(7,15)
	LC.RCX=16
	LC.RCZ=26
	LC.RCB=12
	st.toggle_thunder=False
	st.toggle_rain=False

def start_load():
	load_crate()
	bonus_zone()
	if SKULL_PTF:
		skull_zone()
	load_object()
	load_wumpa()
	load_npc()
	map_setting()

def load_object():
	o.StartRoom(pos=(0,0,-65))
	o.BonusPlatform(pos=(-1.6,1.1,-7.2))
	o.SkullPlatform(pos=(9,2.7,19.25),ID=0)
	dg.FallingZone(pos=(0,-1,-40),s=(32,.1,300),v=True)
	#invisible wall
	o.HitBox(pos=(-1.3,0,-39.5),sca=(.3,10,60))
	o.HitBox(pos=(1.3,0,-39.5),sca=(.3,10,60))
	o.HitBox(pos=(-5.1,0,-8),sca=(.3,10,7))
	o.HitBox(pos=(5.1,0,-8),sca=(.3,10,7))
	o.HitBox(pos=(-1.3,0,14.5),sca=(.3,10,40))
	o.HitBox(pos=(1.3,0,7),sca=(.3,10,25))
	o.HitBox(pos=(10.2,0,30),sca=(.3,10,24))
	o.HitBox(pos=(7.8,0,32),sca=(.3,10,18))
	#hives
	dg.Hive(pos=(.5,.7-.2,-29.7),typ=0,bID=21,bMAX=1)
	dg.Hive(pos=(.5,1.8-.2,1),typ=0,bID=22,bMAX=1)
	dg.Hive(pos=(9.6,2.4,25.8),typ=1,bID=23,bMAX=3)
	#mines
	dg.LandMine(pos=(-.075,.02,-56.3813))
	dg.LandMine(pos=(-.45,0,-41.7))
	dg.LandMine(pos=(0,.5,-28.8))
	dg.LandMine(pos=(0.56,.5,-25.9))
	dg.LandMine(pos=(-.32,.5,-24.3))
	dg.LandMine(pos=(.6,.5,-21.8))
	dg.LandMine(pos=(.1,.6,-16.3))
	dg.LandMine(pos=(0,.6,-7))
	dg.LandMine(pos=(-.2,1.6,2.4))
	dg.LandMine(pos=(.5,1.6,3.6))
	dg.LandMine(pos=(-.2,1.6,5))
	dg.LandMine(pos=(.4,1.6,6.37))
	dg.LandMine(pos=(-.1,1.6,9))
	dg.LandMine(pos=(.45,1.6,10.69))
	dg.LandMine(pos=(-.5,1.6,11.41))
	dg.LandMine(pos=(0,1.6,13.33))
	dg.LandMine(pos=(0,2,19))
	dg.LandMine(pos=(9.4,2.41,30.7))
	dg.LandMine(pos=(8.6,2.41,33.3))
	#e0
	wall_col=color.rgb32(185,185,175)
	#side hills
	floor_sc=18
	o.ObjType_Scene(ID=12,pos=(-2.5,-1,-36.3),sca=1.75,col=wall_col)
	o.ObjType_Scene(ID=12,pos=(2.5,-1,-36.3),sca=1.75,col=wall_col)
	o.ObjType_Scene(ID=12,pos=(-2.2,-1,-13),sca=1.5,col=wall_col)
	o.ObjType_Scene(ID=12,pos=(2.2,-1,-13),sca=1.5,col=wall_col)
	o.ObjType_Scene(ID=12,pos=(-2.2,-1,-11.5),sca=1.5,col=wall_col)
	o.ObjType_Scene(ID=12,pos=(2.2,-1,-11.5),sca=1.5,col=wall_col)
	o.ObjType_Scene(ID=12,pos=(-2.5,-1,-19.5),sca=1.75,col=wall_col)
	o.ObjType_Scene(ID=12,pos=(2.5,-1,-19.5),sca=1.75,col=wall_col)
	o.ObjType_Scene(ID=13,pos=(-2.2,2,4.6),sca=1.35,col=wall_col)
	o.ObjType_Scene(ID=13,pos=(2.2,2,4.6),sca=1.35,col=wall_col)
	o.ObjType_Scene(ID=13,pos=(-2.3,2,19),sca=1.6,col=wall_col)
	o.ObjType_Scene(ID=13,pos=(9-2,2.5,26),sca=1.35,col=wall_col)
	o.ObjType_Scene(ID=13,pos=(9+2,2.5,26),sca=1.35,col=wall_col)
	o.ObjType_Scene(ID=12,pos=(9+2.3,2.5,38.3),sca=1.75,col=wall_col)
	o.ObjType_Scene(ID=12,pos=(9-2.3,2.5,38.3),sca=1.75,col=wall_col)
	#grass side
	side_dist=2.05
	o.ObjType_Scene(ID=10,pos=(-side_dist,-.3,-58),sca=1,ro_y=-90,col=wall_col)
	o.ObjType_Scene(ID=11,pos=(side_dist,-.3,-58),sca=1,ro_y=-90,col=wall_col)
	o.ObjType_Scene(ID=10,pos=(-side_dist,-.3,-50),sca=1,ro_y=-90,col=wall_col)
	o.ObjType_Scene(ID=11,pos=(side_dist,-.3,-50),sca=1,ro_y=-90,col=wall_col)
	o.ObjType_Scene(ID=10,pos=(-side_dist,0,-41.8),sca=1,ro_y=-90,col=wall_col)
	o.ObjType_Scene(ID=11,pos=(side_dist,0,-41.8),sca=1,ro_y=-90,col=wall_col)
	o.ObjType_Scene(ID=10,pos=(-side_dist,.5,-31.5),sca=1,ro_y=-90,col=wall_col)
	o.ObjType_Scene(ID=11,pos=(side_dist,.5,-31.5),sca=1,ro_y=-90,col=wall_col)
	o.ObjType_Scene(ID=10,pos=(-side_dist,.5,-23.5),sca=1,ro_y=-90,col=wall_col)
	o.ObjType_Scene(ID=11,pos=(side_dist,.5,-23.5),sca=1,ro_y=-90,col=wall_col)
	o.ObjType_Scene(ID=10,pos=(-6,.5,-7.3),sca=1,ro_y=-90,col=wall_col)
	o.ObjType_Scene(ID=11,pos=(6,.5,-7.3),sca=1,ro_y=-90,col=wall_col)
	o.ObjType_Scene(ID=10,pos=(-side_dist,1.5,-1.3),sca=1,ro_y=-90,col=wall_col)
	o.ObjType_Scene(ID=11,pos=(side_dist,1.5,-1.3),sca=1,ro_y=-90,col=wall_col)
	o.ObjType_Scene(ID=10,pos=(-side_dist,1.5,12),sca=1,ro_y=-90,col=wall_col)
	o.ObjType_Scene(ID=11,pos=(side_dist,1.5,12),sca=1,ro_y=-90,col=wall_col)
	o.ObjType_Scene(ID=11,pos=(11.2,2.3,18.5),sca=1,ro_y=-90,col=wall_col)
	o.ObjType_Scene(ID=11,pos=(9+side_dist,2.3,33),sca=1,ro_y=-90,col=wall_col)
	o.ObjType_Scene(ID=10,pos=(9-side_dist,2.3,33),sca=1,ro_y=-90,col=wall_col)
	o.ObjType_Floor(ID=7,pos=(0,-1.6,-61.5),sca=floor_sc,rot=(0,90,0))
	o.ObjType_Movable(ID=1,pos=(0,0,-58.5),ptm=2,ptw=1,tu=0,rng=.6)
	o.ObjType_Movable(ID=1,pos=(0,0,-56.4),ptm=0)
	o.ObjType_Floor(ID=7,pos=(0,-1.6,-54),sca=floor_sc,rot=(0,90,0))
	o.ObjType_Floor(ID=7,pos=(1,-1.6,-50),sca=floor_sc,rot=(0,90,0))
	o.ObjType_Floor(ID=7,pos=(-1.2,-1.6,-44.2),sca=18,rot=(0,90,0))
	o.ObjType_Floor(ID=7,pos=(0,-1.6,-41),sca=floor_sc,rot=(0,90,0))
	o.ObjType_Movable(ID=1,pos=(0,0,-47),ptm=0)
	#e1
	o.ObjType_Floor(ID=7,pos=(0,-1.3,-38.5),sca=floor_sc,rot=(0,90,0))
	o.ObjType_Floor(ID=7,pos=(0,-1,-35.9),sca=floor_sc,rot=(0,90,0))
	o.ObjType_Floor(ID=7,pos=(0,-1,-31.9),sca=floor_sc,rot=(0,90,0))
	for snfl0 in range(7):
		o.ObjType_Floor(ID=10,pos=(0,.5,-30+snfl0*2.2),sca=floor_sc,rot=(0,0,0))
	del snfl0
	#e2
	o.ObjType_Floor(ID=10,pos=(0,.5,-18),sca=floor_sc,rot=(0,0,0))#temp
	o.ObjType_Wall(ID=4,pos=(-4.4,1,-6.1),sca=.75,ro_y=0)
	o.ObjType_Wall(ID=4,pos=(4.4,1,-6.1),sca=.75,ro_y=0)
	o.HitBox(pos=(-4.3,1,-5.9),sca=(6,10,.5))
	o.HitBox(pos=(4.3,1,-5.9),sca=(6,10,.5))
	o.ObjType_Floor(ID=7,pos=(-2.2,1,-16),sca=floor_sc,rot=(0,90,0))
	o.ObjType_Floor(ID=7,pos=(2.2,1,-16),sca=floor_sc,rot=(0,90,0))
	o.ObjType_Floor(ID=7,pos=(0,-1,-15.8),sca=floor_sc,rot=(0,90,0))
	o.ObjType_Floor(ID=7,pos=(0,-1,-11.8),sca=floor_sc,rot=(0,90,0))
	o.ObjType_Floor(ID=8,pos=(0,-1,-7.8),sca=floor_sc,rot=(0,90,0))
	o.ObjType_Floor(ID=7,pos=(-4,-1,-7.8),sca=floor_sc,rot=(0,90,0))
	o.ObjType_Floor(ID=7,pos=(4,-1,-7.8),sca=floor_sc,rot=(0,90,0))
	o.ObjType_Floor(ID=8,pos=(0,-.7,-4.8),sca=floor_sc,rot=(0,90,0))
	o.ObjType_Floor(ID=8,pos=(0,-.3,-2.8),sca=floor_sc,rot=(0,90,0))
	o.ObjType_Floor(ID=8,pos=(0,.1,-.8),sca=floor_sc,rot=(0,90,0))
	for snfl1 in range(7):
		o.ObjType_Floor(ID=10,pos=(0,1.6,1.55+snfl1*2.2),sca=floor_sc,rot=(0,0,0))
	del snfl1
	o.ObjType_Floor(ID=7,pos=(4,-1,-7.8),sca=floor_sc,rot=(0,90,0))
	o.ObjType_Floor(ID=7,pos=(0,.1,17),sca=floor_sc,rot=(0,90,0))
	o.ObjType_Floor(ID=7,pos=(0,.4,19),sca=floor_sc,rot=(0,90,0))
	o.ObjType_Floor(ID=7,pos=(0,.7,21),sca=floor_sc,rot=(0,90,0))
	
	o.ObjType_Floor(ID=8,pos=(3,.7,21),sca=floor_sc,rot=(0,90,0))
	o.ObjType_Floor(ID=8,pos=(6,.7,21),sca=floor_sc,rot=(0,90,0))
	o.ObjType_Floor(ID=8,pos=(9,.7,21),sca=floor_sc,rot=(0,90,0))
	o.ObjType_Floor(ID=8,pos=(9,.7,24),sca=floor_sc,rot=(0,90,0))
	#e3
	for snfl2 in range(7):
		o.ObjType_Floor(ID=10,pos=(9,2.4,25.7+snfl2*2.2),sca=floor_sc,rot=(0,0,0))
	del snfl2
	o.ObjType_Wall(ID=4,pos=(-1,1.5,22.81),sca=.75,ro_y=0)
	o.ObjType_Wall(ID=4,pos=(4.3,1.5,22.8),sca=.8,ro_y=0)
	o.ObjType_Wall(ID=4,pos=(13.7,1.5,22.8),sca=.8,ro_y=0)
	o.HitBox(pos=(3,2,22.8),sca=(10,15,.5))
	o.EndRoom(pos=(8,4.2,43.5),c=color.rgb32(180,160,160))
	del wall_col,side_dist
def load_crate():
	#normals
	mt.crate_wall(ID=2,POS=(-.7,.16,-60.8),CNT=[1,2])
	mt.crate_wall(ID=1,POS=(-.7,.76,-11.9),CNT=[2,2])
	mt.crate_wall(ID=2,POS=(3.4,0.76,-7.2),CNT=[1,2])
	mt.crate_wall(ID=1,POS=(.4,1.76,12.3),CNT=[2,2])
	mt.crate_wall(ID=2,POS=(-.7,1.76,14.5),CNT=[1,2])
	mt.crate_wall(ID=1,POS=(9.8,2.46,21.5),CNT=[1,2])
	mt.crate_plane(ID=1,POS=(-4.3,.76,-8),CNT=[3,3])
	mt.crate_plane(ID=2,POS=(2.6,2.46,20.6),CNT=[1,4])
	mt.crate_plane(ID=1,POS=(8.6,2.57,28.5),CNT=[2,3])
	mt.crate_block(ID=1,POS=(4,.76,-8.4),CNT=[3,3,2])
	c.spawn(ID=4,p=(0,.8-.2,-17.8))
	c.spawn(ID=11,p=(.32,.8-.2,-17.8))
	c.spawn(ID=11,p=(-.32,.8-.2,-17.8))
	c.spawn(ID=3,p=(.6,.53,-39.1))
	c.spawn(ID=3,p=(-.4,.76,-15.4))
	c.spawn(ID=3,p=(-.7,2.46,21.4))
	#nitro
	c.spawn(ID=10,p=(-187.4,3.3+.16,49.6))
	c.spawn(ID=12,p=(.1,.16,-50.9))
	c.spawn(ID=12,p=(-.3,.16,-47.0))
	c.spawn(ID=12,p=(-.5,.16,-40.3))
	c.spawn(ID=12,p=(.6,.16,-41.8))
	c.spawn(ID=12,p=(-.5,.66,-27.3))
	c.spawn(ID=12,p=(.6,.66,-23.9))
	c.spawn(ID=12,p=(-.5,.66,-19.8))
	c.spawn(ID=12,p=(0,1.16,-5.8))
	c.spawn(ID=12,p=(-.6,2.16,18.3))
	c.spawn(ID=12,p=(.7,2.46,20.9))
	c.spawn(ID=12,p=(3.6,2.46,21.5))
	c.spawn(ID=12,p=(5.8,2.46,20.3))
	c.spawn(ID=12,p=(9.8,2.46,21.1))
	c.spawn(ID=12,p=(9.4,2.57,33.2))
	#aku
	c.spawn(ID=5,p=(0.7,0.16,-61.0))
	c.spawn(ID=5,p=(-0.5,.76,-35.6))
	c.spawn(ID=5,p=(0.0,1.8+.16,16.7))
	#checkpoints
	c.spawn(ID=6,p=(0.0,.76,-31.5))
	c.spawn(ID=6,p=(0.0,0.76,-7.9))
	c.spawn(ID=6,p=(9.0,2.46,21.1))
def load_wumpa():
	mt.wumpa_row(POS=(0.6,0.20,-50.8),CNT=4,WAY=1)
	mt.wumpa_row(POS=(-0.4,0.20,-44.8),CNT=4,WAY=1)
	mt.wumpa_row(POS=(0.1,0.80,-39.3),CNT=4,WAY=1)
	mt.wumpa_row(POS=(0.1,0.90,-26.4),CNT=4,WAY=1)
	mt.wumpa_row(POS=(0.1,0.90,-23.1),CNT=4,WAY=1)
	mt.wumpa_row(POS=(0.1,1.00,-12.4),CNT=4,WAY=1)
	mt.wumpa_row(POS=(9.0,2.61,25.8),CNT=4,WAY=1)
	mt.wumpa_row(POS=(9.0,2.61,34.4),CNT=4,WAY=1)
def load_npc():
	n.spawn(ID=16,POS=(-.36,.5,-22.33))
	n.spawn(ID=16,POS=(0,1.3,-2.31))
	n.spawn(ID=16,POS=(0,1.6,9.74))
	n.spawn(ID=16,POS=(3.6,2.3,20.58))
	n.spawn(ID=16,POS=(8.6,2.41,30.33))
	n.spawn(ID=18,POS=(0,0,-54),SPD=2,DELAY=1)
	n.spawn(ID=18,POS=(0,1.8,7.35),SPD=3,DELAY=1)
	n.spawn(ID=18,POS=(9,2.5,23.9),SPD=4,DELAY=.5)

## bonus level / gem path
def bonus_zone():
	dg.FallingZone(pos=(0,-38.5,0),s=(60,.1,20),v=True)
	Entity(model='quad',color=color.black,scale=(30,24),position=(0,-37,2))
	for bnw in range(3):
		o.ObjType_Wall(ID=5,pos=(-10+bnw*20,-37,0),sca=.14,ro_y=90,col=color.rgb32(80,170,150))
	etw=.9
	o.ObjType_Floor(ID=0,pos=(0,-37.5+etw,U),sca=4,col=color.gray)
	o.ObjType_Floor(ID=0,pos=(-3,-37+etw,U),sca=4,col=color.gray)
	o.ObjType_Floor(ID=0,pos=(3,-37.5+etw,U),sca=4,col=color.gray)
	o.ObjType_Floor(ID=0,pos=(6,-38+etw,U),sca=4,col=color.gray)
	o.ObjType_Floor(ID=0,pos=(9,-38+etw,U),sca=4,col=color.gray)
	o.BonusPlatform(pos=(10.7,-36.9,U))
	#crates
	mt.bounce_twin(POS=(-3.8,-35.91+.32,U),CNT=1,trs=1.7)
	c.spawn(ID=11,p=(-3.8,-35.91,U))
	c.spawn(ID=13,p=(-2.8,-35.91,-3.0),m=41,l=7)
	c.spawn(ID=8,p=(5.3,-36.91,U))
	c.spawn(ID=3,p=(5.3,-35.3,U))
	c.spawn(ID=1,p=(5.3,-35.3+.32,U))
	c.spawn(ID=2,p=(5.3,-35.3+.64,U))
	c.spawn(ID=4,p=(5.3,-35.3+.96,U))
	c.spawn(ID=8,p=(8.9,-36.91,U))
	c.spawn(ID=9,p=(8.9,-34.8,U),m=41)
	mt.crate_wall(ID=12,POS=(-3.3,-35.91,U),CNT=[1,3])
	mt.crate_wall(ID=12,POS=(5.8,-36.91,U),CNT=[1,3])
	mt.crate_wall(ID=2,POS=(0.7,-36.41,U),CNT=[1,2])
	mt.crate_wall(ID=1,POS=(3.6,-36.41,U),CNT=[1,3])
	mt.crate_wall(ID=4,POS=(6.3,-36.91,U),CNT=[1,2])
	mt.crate_wall(ID=2,POS=(9.7,-36.91,U),CNT=[1,3])
	#wumpa
	mt.wumpa_double_row(POS=(-2.5,-35.87,U),CNT=2)
	mt.wumpa_double_row(POS=(-.9,-36.37,U),CNT=4)
	mt.wumpa_double_row(POS=(2.1,-36.37,U),CNT=3)
	mt.wumpa_double_row(POS=(6.3,-36.87,U),CNT=2)
	mt.wumpa_double_row(POS=(8,-36.87,U),CNT=2)
	del etw

def skull_zone():
	bcx=-200
	o.ObjType_Wall(ID=5,pos=(-198,3.4,38.75),sca=.125,ro_y=90,col=color.rgb32(180,170,180))
	dg.FallingZone(pos=(bcx,1.8,50),s=(64,.1,128),v=True)
	o.SkullPlatform(pos=(-188,3.6,52.2),ID=0)
	dvf=.2
	for bf in range(4):
		o.ObjType_Floor(ID=7,pos=(bcx,1+dvf,U+2*bf),sca=.6,rot=(0,90,0))
		o.ObjType_Floor(ID=7,pos=(bcx,1+dvf,10.5+2*bf),sca=.6,rot=(0,90,0))
		o.ObjType_Floor(ID=7,pos=(bcx,1+dvf,24.5+2*bf),sca=.6,rot=(0,90,0))
	del bf
	o.ObjType_Floor(ID=7,pos=(bcx,1.5+dvf,36),sca=.6,rot=(0,90,0))
	o.ObjType_Floor(ID=7,pos=(bcx,1.5+dvf,38),sca=.6,rot=(0,90,0))
	o.ObjType_Movable(ID=1,pos=(-199.5,3,5),ptm=0)
	o.ObjType_Movable(ID=1,pos=(bcx-.5,3,6.5),ptm=0)
	o.ObjType_Movable(ID=1,pos=(-199.5,3,8),ptm=0)
	o.ObjType_Movable(ID=1,pos=(-199.5,3,18.5),ptm=0)
	o.ObjType_Movable(ID=1,pos=(bcx-.5,3,20),ptm=0)
	o.ObjType_Movable(ID=1,pos=(-199.5,3,21.5),ptm=0)
	o.ObjType_Movable(ID=1,pos=(bcx,3.3,32.8),ptm=0)
	o.ObjType_Floor(ID=8,pos=(-190.5,1.5+dvf,38.7),sca=1,col=color.rgb32(170,180,170),rot=(0,90,0))
	o.ObjType_Floor(ID=8,pos=(-197.5,1.5+dvf,38.7),sca=1,col=color.rgb32(170,180,170),rot=(0,90,0))
	o.ObjType_Floor(ID=7,pos=(-188,1.5+dvf,38),sca=1,col=color.rgb32(170,180,170),rot=(0,90,0))
	o.ObjType_Floor(ID=7,pos=(-188,1.5+dvf,40),sca=1,col=color.rgb32(170,180,170),rot=(0,90,0))
	o.ObjType_Floor(ID=7,pos=(-188,1.5+dvf,42),sca=1,col=color.rgb32(170,180,170),rot=(0,90,0))
	o.ObjType_Floor(ID=7,pos=(-188,1.5+dvf,44),sca=1,col=color.rgb32(170,180,170),rot=(0,90,0))
	o.ObjType_Floor(ID=7,pos=(-188,1.5+dvf,48),sca=1,col=color.rgb32(170,180,170),rot=(0,90,0))
	o.ObjType_Floor(ID=7,pos=(-188,1.5+dvf,50),sca=1,col=color.rgb32(170,180,170),rot=(0,90,0))
	o.ObjType_Floor(ID=8,pos=(-188,1.5+dvf,52),sca=1,col=color.rgb32(170,180,170),rot=(0,90,0))
	#scene
	wall_col=color.rgb32(185,185,175)
	for sdh in range(6):
		o.ObjType_Scene(ID=10,pos=(-200-2.2,2.35+sdh/10,-4+sdh*8),sca=1,ro_y=-90,col=wall_col)
		if sdh < 5:
			o.ObjType_Scene(ID=11,pos=(-200+2.2,2.75,-4+sdh*8),sca=1,ro_y=-90,col=wall_col)
	del sdh
	o.ObjType_Scene(ID=11,pos=(-200+2.2,3,33.8),sca=(.75,1,1),ro_y=-90,col=wall_col)
	o.ObjType_Scene(ID=11,pos=(-185.9,3,36),sca=1,ro_y=-90,col=wall_col)
	o.ObjType_Scene(ID=11,pos=(-185.9,3,44),sca=1,ro_y=-90,col=wall_col)
	o.ObjType_Scene(ID=10,pos=(-190.1,3,43.5),sca=1,ro_y=-90,col=wall_col)
	o.ObjType_Scene(ID=13,pos=(-188-2.25,3.4,50.6),sca=1.6,col=wall_col)
	o.ObjType_Scene(ID=13,pos=(-188+1.8,3.4,50.6),sca=1.5,col=wall_col)
	o.ObjType_Scene(ID=11,pos=(-188,3,54),sca=1,ro_y=180,col=wall_col)
	o.ObjType_Scene(ID=12,pos=(-189.8,2.6,39),sca=1.25,ro_y=180,col=wall_col)
	#npc
	n.spawn(ID=15,POS=(bcx,3,.7),MTYP=1)
	n.spawn(ID=16,POS=(-188,3.3,49.7))
	#dg.TikkiSculpture(pos=(-200.5,2.8,17),spd=3,wait=.5,lst=[(-200.5,2.8,17),(-199.5,2.8,15),(-200.5,2.8,13),(-199.5,2.8,11),(-200.5,2.8,10),(-199.5,2.8,11),(-200.5,2.8,13),(-199.5,2.8,15),(-200.5,2.8,17)])
	#dg.TikkiSculpture(pos=(-188.8,3.3,44.6),spd=6,wait=.3,lst=[(-188.8,3.3,44.6),(-187.4,3.3,44.6),(-187.4,3.3,43.1),(-188.8,3.3,43.1)])
	#dg.TikkiSculpture(pos=(-188.8,3.3,40.4),spd=4,wait=.3,lst=[(-188.8,3.3,40.4),(-187.4,3.3,39)])
	dg.Hive(pos=(-200.7,2.8,23.7),typ=1,bID=51,bMAX=2)
	#invisible walls
	o.HitBox(pos=(bcx-1.3,0,U),sca=(.3,20,120))
	o.HitBox(pos=(bcx+1.3,0,7),sca=(.3,20,60))
	o.HitBox(pos=(-188+1.3,0,30),sca=(.3,20,60))
	o.HitBox(pos=(-188-1.3,0,48.3),sca=(.3,20,20))
	o.HitBox(pos=(-197.5,0,38.8),sca=(16,20,.5))
	o.HitBox(pos=(-188,3,53),sca=(8,20,.5))
	#mines
	dg.LandMine(pos=(-199.5,2.8,24.8))
	dg.LandMine(pos=(-200.6,2.8,25.6))
	dg.LandMine(pos=(-200,2.8,27.6))
	dg.LandMine(pos=(-199.4,2.8,27.6))
	dg.LandMine(pos=(-200.6,2.8,31.3))
	dg.LandMine(pos=(-199.3,2.8,31.3))
	#wumpa
	mt.wumpa_plane(POS=(-200.6,3,-1.9),CNT=[3,3])
	mt.wumpa_plane(POS=(-200.2,3,1.6),CNT=[3,3])
	mt.wumpa_plane(POS=(-199.8,3,10.5),CNT=[2,2])
	mt.wumpa_plane(POS=(-200.7,3,12.1),CNT=[2,2])
	mt.wumpa_plane(POS=(-199.8,3,13.8),CNT=[2,2])
	mt.wumpa_plane(POS=(-200.7,3,15.2),CNT=[2,2])
	mt.wumpa_double_row(POS=(-198.5,3.63,38.0),CNT=6)
	mt.wumpa_double_row(POS=(-191.3,3.63,37.8),CNT=5)
	mt.wumpa_plane(POS=(-188.1,3.50,37.9),CNT=[3,4])
	mt.wumpa_plane(POS=(-187.9,3.50,47.0),CNT=[2,4])
	#boxes
	mt.crate_plane(ID=0,POS=(-200.0-.32,2.96-.16,-5.7),CNT=[3,3])
	mt.crate_plane(ID=0,POS=(-200.0-.32,2.96-.16,-7.7),CNT=[3,3])
	c.spawn(ID=4,p=(-200.0,2.96-.16+.32,-7.7+.32))
	mt.bounce_twin(POS=(-200.0,2.96,0.6),trs=1.7)
	mt.crate_plane(ID=12,POS=(-201,2.96,3.9),CNT=[7,1])
	mt.crate_plane(ID=12,POS=(-201,2.96,9.4),CNT=[7,1])
	mt.crate_plane(ID=12,POS=(-201,3.46,35.0),CNT=[2,1])
	mt.crate_plane(ID=12,POS=(-199.6,3.46,35.0),CNT=[2,1])
	mt.crate_wall(ID=12,POS=(-199.3,2.96,12.0),CNT=[1,2])
	mt.crate_wall(ID=2,POS=(-200.7,2.96,11.0),CNT=[1,2])
	mt.crate_wall(ID=12,POS=(-200.7,2.96,14.2),CNT=[1,2])
	mt.crate_wall(ID=1,POS=(-199.4,2.96,16.1),CNT=[1,2])
	mt.crate_wall(ID=11,POS=(-199.6,2.96,17.1),CNT=[2,2])
	mt.box_wall_mixxed(POS=(-200.7,2.96,11.3),ID=(1,2))
	mt.box_quad_mixxed(POS=(-188.0,3.46,43.9),ID=(1,2))
	mt.crate_block(ID=14,POS=(-200.3,3.46,36.3),CNT=[3,3,2])
	mt.crate_plane(ID=11,POS=(-188.9,3.46,37.0),CNT=[7,1])
	mt.crate_wall(ID=2,POS=(-188.5,3.46,47.1),CNT=[1,2])
	c.spawn(ID=1,p=(-188.7,3.46,39.1))
	c.spawn(ID=4,p=(-187.2,3.46,40.2))
	c.spawn(ID=1,p=(-199.5,2.96,26.1))
	c.spawn(ID=2,p=(-200.8,2.96,27.8))
	c.spawn(ID=1,p=(-199.4,2.96,29.4))
	c.spawn(ID=2,p=(-199.9,2.96,31.3))
	c.spawn(ID=5,p=(-200.1,3.46,35.0))
	c.spawn(ID=1,p=(-200.6,2.96,-2.7))
	c.spawn(ID=12,p=(-199.5,2.96,-1.6))
	c.spawn(ID=1,p=(-200.8,2.96,2.4))
	c.spawn(ID=12,p=(-199.3,2.96,2.7))
	c.spawn(ID=12,p=(-200.7,3.16,6.4))
	c.spawn(ID=12,p=(-199.2,3.16,8.0))
	c.spawn(ID=12,p=(-199.3,3.16,18.5))
	c.spawn(ID=12,p=(-200.6,3.16,20.0))
	c.spawn(ID=12,p=(-199.3,3.16,21.6))
	c.spawn(ID=12,p=(-200.4,2.96,29.1))
	c.spawn(ID=12,p=(-200.3,3.46,32.7))
	mt.crate_plane(ID=3,POS=(-195.6,3.24,38),CNT=[6,1])
	mt.crate_plane(ID=12,POS=(-195.6,3.24-.32,38),CNT=[6,1])
	mt.crate_plane(ID=2,POS=(-195.6,5,38),CNT=[6,1])
	mt.crate_plane(ID=11,POS=(-195.6,5+.32,38),CNT=[6,1])
	mt.crate_plane(ID=3,POS=(-193.4,3.24,38),CNT=[3,1])
	mt.crate_plane(ID=2,POS=(-193.4,5,38),CNT=[3,1])
	mt.crate_plane(ID=11,POS=(-193.4,5+.32,38),CNT=[3,1])
	mt.box_quad_mixxed(POS=(-187.5,3.46,42.2),ID=(14,2))
	mt.box_quad_mixxed(POS=(-188.7,3.46,41.1),ID=(14,4))