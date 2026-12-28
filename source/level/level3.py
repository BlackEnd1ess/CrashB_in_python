import objects,map_tools,status,crate,npc,sys,os,_loc,danger,settings,random
sys.path.append(os.path.join(os.path.dirname(__file__),'..'))
from ursina import Entity,color
from ursina.shaders import *
from item import ExtraLive

mt=map_tools
o=objects
st=status
dg=danger
LC=_loc
c=crate
n=npc
U=-3

SKULL_PTF=False
GEM_VNUM=5

def map_setting():
	LC.FOG_L_COLOR=color.rgb32(25,45,25)
	LC.FOG_B_COLOR=color.rgb32(25,45,25)
	LC.SKY_BG_COLOR=color.rgb32(140,0,60)
	LC.AMB_M_COLOR=color.rgb32(240,200,170)
	LC.LV_DST=(16,20)
	LC.BN_DST=(5,20)
	LC.RCX=12
	LC.RCB=6
	LC.RCZ=34
	st.toggle_thunder=False
	st.toggle_rain=False

def start_load():
	load_crate()
	bonus_zone()
	if GEM_VNUM in st.COLOR_GEM or settings.debg:
		gem_zone()
	load_object()
	load_wumpa()
	load_npc()
	map_setting()

def load_object():
	o.StartRoom(pos=(0,0,-32.2))
	o.EndRoom(pos=(-1,3.7,88),c=color.rgb32(200,210,200))
	o.BonusPlatform(pos=(.85,1.3,.85*8))
	o.InvWall(pos=(-2.5,0,20),sca=(.5,15,140))
	o.InvWall(pos=(2.5,0,20),sca=(.5,15,140))
	o.GemPlatform(pos=(.8,.1,-5),ID=GEM_VNUM)
	#river walls
	rv_col=color.rgb32(140,140,160)
	for rvw0 in range(2):
		o.ObjType_Scene(ID=3,pos=(0,.3,-20+rvw0*17),sca=(.15,.16,.15),ro_y=90,col=rv_col)
		o.ObjType_Scene(ID=4,pos=(-.75,.3,-20+rvw0*17),sca=(.15,.16,.15),ro_y=90,col=rv_col)
	for rvw1 in range(4):
		o.ObjType_Scene(ID=3,pos=(0,1.3,10+rvw1*17),sca=(.15,.16,.15),ro_y=90,col=rv_col)
		o.ObjType_Scene(ID=4,pos=(-.75,1.3,10+rvw1*17),sca=(.15,.16,.15),ro_y=90,col=rv_col)
	for rvw2 in range(3):
		o.ObjType_Scene(ID=3,pos=(0,2.3,71+rvw2*17),sca=(.15,.16,.15),ro_y=90,col=rv_col)
		o.ObjType_Scene(ID=4,pos=(-.75,2.3,71+rvw2*17),sca=(.15,.16,.15),ro_y=90,col=rv_col)
	del rvw0,rvw1,rvw2,rv_col
	#bushes
	for bs0 in range(18):
		o.ObjType_Vegetation(ID=1,pos=(-2.3,1.9+random.uniform(-.1,.1),-28+bs0*1.5),sca=.025,rot=(0,135,0),col=color.green)
		o.ObjType_Vegetation(ID=1,pos=(2.3,1.6+random.uniform(-.1,.1),-28+bs0*1.5),sca=.025,rot=(0,-135,0),col=color.green)
	for bs1 in range(38):
		o.ObjType_Vegetation(ID=1,pos=(-2.3,2.9+random.uniform(-.1,.1),0+bs1*1.5),sca=.025,rot=(0,135,0),col=color.green)
		o.ObjType_Vegetation(ID=1,pos=(2.3,2.6+random.uniform(-.1,.1),0+bs1*1.5),sca=.025,rot=(0,-135,0),col=color.green)
	for bs2 in range(15):
		o.ObjType_Vegetation(ID=1,pos=(-2.3,3.9+random.uniform(-.1,.1),62+bs2*1.5),sca=.025,rot=(0,135,0),col=color.green)
		o.ObjType_Vegetation(ID=1,pos=(2.3,3.6+random.uniform(-.1,.1),62+bs2*1.5),sca=.025,rot=(0,-135,0),col=color.green)
	del bs0,bs1,bs2
	#tree
	o.ObjType_Vegetation(ID=6,pos=(-2.1,1.6,82.5),sca=1,rot=(0,180,0),col=color.light_gray)
	o.ObjType_Vegetation(ID=6,pos=(2.3,1.6,82.5),sca=1,rot=(0,180,0),col=color.light_gray)
	o.ObjType_Vegetation(ID=6,pos=(-2.8,2,84),sca=1,rot=(0,180,0),col=color.light_gray)
	o.ObjType_Vegetation(ID=6,pos=(2.4,2,84),sca=1,rot=(0,180,0),col=color.light_gray)
	
	o.ObjType_Vegetation(ID=0,pos=(-1,4.2,82),sca=2,rot=(0,0,0),col=color.rgb32(0,170,0))
	o.ObjType_Vegetation(ID=0,pos=(0,4.5,82.1),sca=2,rot=(0,0,0),col=color.rgb32(0,170,0))
	o.ObjType_Vegetation(ID=0,pos=(1,4.2,82.11),sca=2,rot=(0,0,0),col=color.rgb32(0,170,0))
	#stage
	o.ObjType_Floor(ID=1,pos=(0,.2,-20),sca=1,rot=(0,90,0),col=color.rgb32(100,100,0))
	o.ObjType_Floor(ID=1,pos=(0,.2,-10),sca=1,rot=(0,90,0),col=color.rgb32(100,100,0))
	o.ObjType_Floor(ID=1,pos=(0,2,60),sca=1,rot=(0,90,0),col=color.rgb32(100,100,0))
	#platforms
	ptco=color.rgb32(200,200,200)
	o.ObjType_Movable(ID=0,pos=(0,0,-24.8),ptm=2,drc=0,ptw=1.5,col=ptco)
	o.ObjType_Movable(ID=0,pos=(0,0,-23.25),ptm=1,ptw=1.5,pts=3,col=ptco)
	o.ObjType_Movable(ID=0,pos=(0,.4,-1.3),ptm=0,col=ptco)
	o.ObjType_Movable(ID=0,pos=(0,0,-7),ptm=0,col=ptco)
	o.ObjType_Movable(ID=0,pos=(0,1,0),ptm=0,col=ptco)
	o.ObjType_Movable(ID=0,pos=(-.3,1,11.5),ptm=2,ptw=1.5,col=ptco)
	o.ObjType_Movable(ID=0,pos=(-.85,1,52.5),ptm=2,ptw=1.5,drc=1,col=ptco)
	o.ObjType_Movable(ID=0,pos=(.85,1,52.5),ptm=0,col=ptco)
	o.ObjType_Movable(ID=0,pos=(0,1.25,56.5),ptm=0,col=ptco)
	o.ObjType_Movable(ID=0,pos=(0,2,77.3),ptm=2,drc=1,ptw=1.5,col=ptco)
	#blocks
	block_color=color.rgb32(220,180,150)
	big_block_scale=(9,8,9)
	tH=-.2
	#e0
	o.spw_block(p=(0,tH,-29),vx=[1,1],ID=2)
	o.ObjType_Floor(ID=2,pos=(0,tH-.1,-27.3),rot=(0,0,0),sca=big_block_scale,col=block_color)
	o.spw_block(p=(-1,tH,-17),vx=[3,1],ID=2)
	o.ObjType_Floor(ID=2,pos=(0,tH-.1,-14.5),rot=(0,0,0),sca=big_block_scale,col=block_color)
	o.spw_block(p=(0,tH,-5),vx=[1,4],ID=2)
	#e1
	nh=1.09
	o.spw_block(ID=2,p=(.85,tH+nh,0),vx=[1,6])
	o.spw_block(ID=2,p=(-.85,tH+nh,2),vx=[1,1])
	o.spw_block(ID=2,p=(-.85,tH+nh,.85*5),vx=[2,1])
	o.spw_block(ID=2,p=(-.85,tH+nh,.85*5),vx=[1,8])
	o.spw_block(ID=2,p=(0,tH+nh,.85*8),vx=[2,1])
	o.spw_block(ID=2,p=(0,tH+nh,13),vx=[1,3])
	o.ObjType_Block(ID=2,pos=(0,tH+nh,17),sca=.35)
	o.ObjType_Block(ID=2,pos=(0,tH+nh,19),sca=.35)
	o.spw_block(ID=2,p=(-.85,tH+nh,23),vx=[2,1])
	o.spw_block(ID=2,p=(0,tH+nh,26),vx=[2,1])
	o.spw_block(ID=2,p=(-.85,tH+nh,29),vx=[2,1])
	o.spw_block(ID=2,p=(0,tH+nh,32),vx=[1,2])
	o.ObjType_Floor(ID=2,pos=(0,tH+nh-.1,41.3),sca=big_block_scale,col=block_color)
	o.spw_block(ID=2,p=(.85,tH+nh,40.5+.85*3),vx=[1,4])
	o.spw_block(ID=2,p=(-.85,tH+nh,40.5+.85*7),vx=[3,1])
	o.spw_block(ID=2,p=(-.85,tH+nh,40.5+.85*8),vx=[1,4])
	#e3
	lb=1.79
	o.spw_block(ID=2,p=(0,1.72,57.4),vx=[1,1])
	o.spw_block(ID=2,p=(0,lb,66.5),vx=[1,3])
	o.spw_block(ID=2,p=(0,lb,66.5+.85*7),vx=[1,4])
	o.spw_block(ID=2,p=(0,lb,80),vx=[1,5])
	o.spw_block(ID=2,p=(.85,lb,80+.85),vx=[1,1])
	#side_block_walls
	o.ObjType_Deco(ID=8,pos=(2.65,.5,-12),sca=(1,1,.85),rot=(0,-90,0),col=color.rgb32(120,130,160))
	o.ObjType_Deco(ID=8,pos=(-3,.5,-12.5),sca=(1,1,.85),rot=(0,90,0),col=color.rgb32(120,130,160))
	o.ObjType_Deco(ID=8,pos=(2.4,.8,0),sca=(1,1,.85),rot=(0,-90,0),col=color.rgb32(120,130,160))
	o.ObjType_Deco(ID=8,pos=(-3,.8,-.5),sca=(1,1,.85),rot=(0,90,0),col=color.rgb32(120,130,160))
	o.ObjType_Deco(ID=8,pos=(2.4,.8,17),sca=(1,1,.85),rot=(0,-90,0),col=color.rgb32(120,130,160))
	o.ObjType_Deco(ID=8,pos=(-3,.8,16.5),sca=(1,1,.85),rot=(0,90,0),col=color.rgb32(120,130,160))
	o.ObjType_Deco(ID=8,pos=(2.4,.8,33),sca=(1,1,.85),rot=(0,-90,0),col=color.rgb32(120,130,160))
	o.ObjType_Deco(ID=8,pos=(-2.7,.8,33.5),sca=(1,1,.85),rot=(0,90,0),col=color.rgb32(120,130,160))
	o.ObjType_Deco(ID=8,pos=(2.4,1.1,50),sca=(1,1,.85),rot=(0,-90,0),col=color.rgb32(120,130,160))
	o.ObjType_Deco(ID=8,pos=(-3,1.1,50.5),sca=(1,1,.85),rot=(0,90,0),col=color.rgb32(120,130,160))
	o.ObjType_Deco(ID=8,pos=(2.5,1.8,59.6),sca=(1.4,1,.85),rot=(0,-90,0),col=color.rgb32(120,130,160))
	o.ObjType_Deco(ID=8,pos=(-2.7,1.8,59.6),sca=(1.4,1,.85),rot=(0,90,0),col=color.rgb32(120,130,160))
	o.ObjType_Deco(ID=8,pos=(2.5,1.8,77),sca=(1.2,1,.85),rot=(0,-90,0),col=color.rgb32(120,130,160))
	o.ObjType_Deco(ID=8,pos=(-2.7,1.8,77.5),sca=(1.1,1,.85),rot=(0,90,0),col=color.rgb32(120,130,160))
	#cobblestones underwater
	o.ObjType_Deco(ID=4,pos=(0,.01,-29),sca=(1.3,1.1,1),rot=(0,0,0))
	for cbb in range(3):
		o.ObjType_Deco(ID=4,pos=(0,0-cbb/7,-19+cbb*10),sca=(1.3,1.1,1),rot=(0,0,0))
	for cbc in range(6):
		o.ObjType_Deco(ID=4,pos=(0,.9-cbc/7,8+cbc*10),sca=(1.3,1.1,1),rot=(0,0,0))
	for cbe in range(4):
		o.ObjType_Deco(ID=4,pos=(0,1.9-cbe/7,65+cbe*10),sca=(1.3,1.1,1),rot=(0,0,0))
	del cbb,cbc,cbe
	#waterflow
	wtcol=165
	o.WaterFlow(pos=(0,-.291,-16),sca=(5,32))
	o.WaterFlow(pos=(0,.7,30),sca=(5,62))
	o.WaterFlow(pos=(0,1.7,73),sca=(5,32))
	#waterfall
	o.Waterfall(pos=(0,.2,-1),sca=(5,1))
	o.Waterfall(pos=(0,1.2,57),sca=(5,1))
def load_crate():
	if not st.level_index in st.COLOR_GEM:
		c.spawn(ID=16,p=(0,.24+.16,-21))
	#crate
	u0=.82
	mt.crate_wall(ID=1,POS=(.5,.1,-27.1),CNT=[1,2])
	mt.crate_wall(ID=1,POS=(-1.4,.24+.16,-21.6),CNT=[1,2])
	c.spawn(ID=4,p=(1.2,.24+.16,-21.4))
	mt.crate_plane(ID=2,POS=(-.85,-.05+.16,-15),CNT=[1,2])
	mt.bounce_twin(POS=(1.6,.24+.16,-11.5),CNT=1)
	mt.crate_wall(ID=2,POS=(-.2,.16,-3.8),CNT=[2,1])
	mt.crate_wall(ID=1,POS=(.65,1.05+.16,2.5),CNT=[2,1])
	mt.crate_row(ID=1,POS=(0,u0,19.7),CNT=6,WAY=1)
	mt.crate_wall(ID=1,POS=(1.6,2.2,58.4),CNT=[1,3])
	mt.crate_wall(ID=14,POS=(.7,.125,-17),CNT=[1,2])
	c.spawn(ID=14,p=(-.8,1.21,2))
	c.spawn(ID=1,p=(0,u0,24.5))
	c.spawn(ID=2,p=(0,u0,27.5))
	c.spawn(ID=3,p=(0,u0+.32,27.5))
	c.spawn(ID=1,p=(0,u0,30.5))
	c.spawn(ID=2,p=(0,u0,34.5))
	c.spawn(ID=3,p=(0,u0,35.5))
	c.spawn(ID=1,p=(-1,u0,35.5))
	c.spawn(ID=2,p=(-1,u0,36.5))
	c.spawn(ID=1,p=(-1,u0,37.5))
	c.spawn(ID=3,p=(0,u0,37.5))
	c.spawn(ID=1,p=(0,u0,38.5))
	c.spawn(ID=4,p=(0,u0,39.5))
	c.spawn(ID=2,p=(-1.4,.24+.16,-11.5))
	mt.crate_plane(ID=1,POS=(-.4,u0,44),CNT=[2,3])
	mt.crate_plane(ID=1,POS=(.3,u0,48),CNT=[2,2])
	c.spawn(ID=9,p=(1.3,1.16,52.4),m=1)
	for _c in range(10):
		c.spawn(ID=13,p=(0,u0,52.4+.32*_c),m=1,l=0)
	mt.crate_plane(ID=1,POS=(0,1.8,70),CNT=[1,3])
	c.spawn(ID=10,p=(.85,1.97+.16,80.85))
	mt.crate_wall(ID=1,POS=(-.175,1.05+.16,14.5),CNT=[2,1])
	mt.crate_row(ID=1,POS=(-.85,1.05+.16,40.4),CNT=2,WAY=1)
	c.spawn(ID=7,p=(-1,2.04+.16,58.4))
	mt.crate_row(ID=1,POS=(-1,4.5,58.4),CNT=4,WAY=2)
	mt.bounce_twin(POS=(1,2.04+.16,58.4),CNT=1)
	#aku
	c.spawn(ID=5,p=(-.85,1.05+.16,9.3))
	#checkpoints
	c.spawn(ID=6,p=(0,.24+.16,-9.2))
	c.spawn(ID=6,p=(0,1.05+.16,32.8))
	c.spawn(ID=6,p=(.85,1.05+.16,44.6))
	c.spawn(ID=6,p=(0,2.04+.16,58.5))
def load_wumpa():
	mt.wumpa_row(POS=(0,.15,-28.3),CNT=2,WAY=1)
	mt.wumpa_row(POS=(0,.44,-20.4),CNT=3,WAY=1)
	mt.wumpa_row(POS=(0,.44,-11),CNT=2,WAY=1)
	mt.wumpa_row(POS=(.9,1.25,-.2),CNT=3,WAY=1)
	mt.wumpa_row(POS=(-.8,1.25,5),CNT=4,WAY=1)
	mt.wumpa_row(POS=(0,1.18,19.7),CNT=2,WAY=1)
	mt.wumpa_row(POS=(.8,1.25,42.1),CNT=3,WAY=1)
	mt.wumpa_row(POS=(-.8,1.25,47.2),CNT=3,WAY=1)
	mt.wumpa_row(POS=(0,1.18,52.4),CNT=4,WAY=1)
	mt.wumpa_row(POS=(0,2.15,66.4),CNT=2,WAY=1)
	mt.wumpa_row(POS=(0,2.15,72.4),CNT=2,WAY=1)
	mt.wumpa_row(POS=(0,2.15,79.9),CNT=2,WAY=1)
	mt.wumpa_row(POS=(-.6,.44,-11.4),CNT=5,WAY=0)
	mt.wumpa_row(POS=(-.2,1.25,6.8),CNT=2,WAY=0)
	mt.wumpa_row(POS=(-.3,1.25,46.4),CNT=4,WAY=0)
	mt.wumpa_row(POS=(-.7,.15,-17),CNT=4,WAY=0)
	mt.wumpa_plane(POS=(.5,.15,-15.1),CNT=[1,3])
	mt.wumpa_plane(POS=(0,.15,-5.2),CNT=[1,3])
	mt.wumpa_plane(POS=(0,1.25,40.5),CNT=[3,3])
def load_npc():
	n.Hippo(POS=(0,1.8,64.7))
	n.Hippo(POS=(0,1.8,63))
	n.spawn(ID=7,POS=(-.85,1.05,29))
	n.spawn(ID=7,POS=(.85,1.05,25.8))
	n.spawn(ID=7,POS=(-.85,1.05,23))
	n.spawn(ID=7,POS=(0,1.05,41.4))
	n.spawn(ID=7,POS=(0,1.95,74.1))
	n.spawn(ID=2,POS=(0,1.05,4.2))
	n.Bird(pos=(0,.1,-14.5))
	n.Bird(pos=(-.7,.1,-13.8))
	n.Bird(pos=(.9,1.2,3.1))
	n.Bird(pos=(.8,1.2,45.7))
	n.Bird(pos=(-.1,1.2,6.6))
	n.Bird(pos=(0,1.2,13.7))
	n.Bird(pos=(0,1.2,16.9))
	n.Bird(pos=(0,1.2,19))
	n.Butterfly(pos=(0,.2,-26.5),typ=1,rng=1)
	n.Butterfly(pos=(0,.3,-19.1),typ=2,rng=1)
	n.Butterfly(pos=(-.8,.5,-6.1),typ=3,rng=1)
	n.Butterfly(pos=(0,1.2,32.8),typ=4,rng=1)
	n.Butterfly(pos=(0,1.9,47.2),typ=1,rng=1)

## bonus level / gem path
def bonus_zone():
	tree_sc=1
	dg.FallingZone(pos=(0,-40,0),s=(64,1,64))
	o.ObjType_Background(ID=1,pos=(0,-45,34.9),sca=(100,20,.1),col=color.rgb32(100,140,100),txa=(7,1),UL=True)
	o.ObjType_Background(ID=1,pos=(0,-60,34.8),sca=(100,20,.1),col=color.rgb32(100,140,100),txa=(7,1),UL=True)
	o.ObjType_Background(ID=2,pos=(10,-40,35),sca=(80,35),col=color.rgb32(100,60,80),txa=(1,1),UL=True)
	mt.wumpa_double_row(POS=(12.8,-35,U),CNT=6)
	mt.wumpa_double_row(POS=(-.5,-36.5,U),CNT=4)
	mt.wumpa_row(POS=(1.5,-36.35,U),CNT=3,WAY=0)
	mt.wumpa_row(POS=(3.5,-35.35,U),CNT=3,WAY=0)
	mt.wumpa_row(POS=(5.5,-34.85,U),CNT=3,WAY=0)
	mt.wumpa_row(POS=(17.5,-35.35,U),CNT=3,WAY=0)
	o.ObjType_Floor(ID=3,pos=(2,-39,U+1.2),sca=tree_sc,col=color.rgb32(150,170,150),rot=(0,90,0))
	o.ObjType_Floor(ID=3,pos=(4,-39,U+1.2),sca=tree_sc,col=color.rgb32(150,170,150),rot=(0,90,0))
	o.ObjType_Floor(ID=3,pos=(6,-38.5,U+1.2),sca=tree_sc,col=color.rgb32(150,170,150),rot=(0,90,0))
	mt.crate_row(ID=0,POS=(-1,-37,U),WAY=0,CNT=7)
	mt.bounce_twin(POS=(7.2,-36,U),CNT=5,trs=1.65)
	o.ObjType_Floor(ID=3,pos=(9.5,-38.5,U+1.2),sca=tree_sc,col=color.rgb32(150,170,150),rot=(0,90,0))
	o.ObjType_Floor(ID=3,pos=(10.5,-38,U+1.2),sca=tree_sc,col=color.rgb32(150,170,150),rot=(0,90,0))
	o.ObjType_Floor(ID=3,pos=(11.5,-38,U+1.2),sca=tree_sc,col=color.rgb32(150,170,150),rot=(0,90,0))
	o.ObjType_Scene(ID=5,pos=(-5,-43,4),sca=.2,ro_y=90,col=color.light_gray)
	o.ObjType_Scene(ID=5,pos=(8,-43,3.9),sca=.2,ro_y=90,col=color.light_gray)
	o.ObjType_Scene(ID=5,pos=(21,-43,3.9),sca=.2,ro_y=90,col=color.light_gray)
	o.ObjType_Scene(ID=5,pos=(-3,-44,6),sca=.2,ro_y=90,col=color.light_gray)
	o.ObjType_Scene(ID=5,pos=(6,-44,5.9),sca=.2,ro_y=90,col=color.light_gray)
	o.ObjType_Scene(ID=5,pos=(19,-44,6),sca=.2,ro_y=90,col=color.light_gray)
	c.spawn(ID=11,p=(12.5,-36,U))
	mt.crate_row(ID=12,POS=(12.82,-36,U),WAY=0,CNT=7)
	mt.crate_row(ID=1,POS=(12.82,-35.68,U),WAY=0,CNT=7)
	o.ObjType_Floor(ID=3,pos=(16,-38,U+1.2),sca=tree_sc,col=color.rgb32(150,170,150),rot=(0,90,0))
	o.ObjType_Floor(ID=3,pos=(18,-38,U+1.2),sca=tree_sc,col=color.rgb32(150,170,150),rot=(0,90,0))
	mt.crate_wall(ID=1,POS=(16,-35.65+.16,U+.1),CNT=[2,2])
	c.spawn(ID=2,p=(4,-36.65+.16,U+.1))
	c.spawn(ID=4,p=(5.8,-35.1,U))
	mt.crate_row(ID=2,POS=(10.4,-35.65+.16,U+.1),CNT=4,WAY=0)
	o.BonusPlatform(pos=(19.3,-35.7,U))

def gem_zone():
	blh=-.2
	box_wtr=-.16
	block_col=color.rgb32(150,120,190)
	sg=(.0225,.0265,.025)
	sr=(-.0225,.0265,.025)
	ptco=color.rgb32(200,200,200)
	sh=color.gray
	o.InvWall(pos=(200+-2.5,0,40),sca=(.5,15,140))
	o.InvWall(pos=(200+2.5,0,40),sca=(.5,15,140))
	o.InvWall(pos=(200,0,72),sca=(20,15,.5))
	Entity(model='quad',position=(200,-20,75),scale=(20,40),color=color.black)
	o.WaterFlow(pos=(200,-.291,30),sca=(5,80))
	for cld in range(7):#cobblestones
		o.ObjType_Deco(ID=4,pos=(200,0-cld/7,0+cld*10),sca=(1.3,1.1,1),rot=(0,0,0))
	for vw in range(6):#side_scene
		o.ObjType_Scene(ID=3,pos=(200,.3,-20+vw*17),sca=(.15,.16,.15),ro_y=90,col=color.rgb32(90,90,90))
		o.ObjType_Scene(ID=4,pos=(200-.75,.3,-20+vw*17),sca=(.15,.16,.15),ro_y=90,col=color.rgb32(90,90,90))
	for jvb in range(4):#side_block
		o.ObjType_Deco(ID=8,pos=(200-2.45,.5,4+jvb*17),sca=(1,1,.85),rot=(0,90,0),col=color.rgb32(110,120,150))
		o.ObjType_Deco(ID=8,pos=(200+2.45,.5,4+jvb*17),sca=(1,1,.85),rot=(0,-90,0),col=color.rgb32(110,120,150))

	for bsc in range(51):
		o.ObjType_Vegetation(ID=1,pos=(200-2.3,1.9+random.uniform(-.1,.1),-6+bsc*1.5),sca=.025,rot=(0,110,0),col=color.green)
		o.ObjType_Vegetation(ID=1,pos=(200+2.3,1.6+random.uniform(-.1,.1),-6+bsc*1.5),sca=.025,rot=(0,-110,0),col=color.green)

	del cld,vw,jvb
	o.ObjType_Deco(ID=8,pos=(200-3.1,.5,71),sca=(1.3,1.1,.85),rot=(0,90,0),col=color.rgb32(110,120,150))
	o.ObjType_Deco(ID=8,pos=(200+3.2,.5,71),sca=(1.3,1.1,.85),rot=(0,-90,0),col=color.rgb32(110,120,150))
	o.ObjType_Deco(ID=8,pos=(200,.5,72),sca=(1.4,1.1,.4),rot=(0,0,0),col=color.rgb32(110,120,150))
	o.spw_block(ID=2,p=(200,blh,-3),vx=[1,3],col=block_col)
	o.spw_block(ID=2,p=(200,blh,1),vx=[1,3],col=block_col)
	o.ObjType_Movable(ID=0,pos=(200,0,4),ptm=2,ptw=.5,col=ptco,tu=0)
	o.ObjType_Movable(ID=0,pos=(200,0,5.5),ptm=2,ptw=.5,col=ptco,tu=1)
	o.ObjType_Movable(ID=0,pos=(200,0,7),ptm=2,ptw=.5,col=ptco,tu=0)
	o.spw_block(ID=2,p=(200,blh,8),vx=[2,1],col=block_col)
	o.spw_block(ID=2,p=(200,blh,8.85),vx=[1,4],col=block_col)
	o.ObjType_Movable(ID=0,pos=(200,0,13),ptm=1,tu=0,ptw=1,col=ptco)
	o.ObjType_Movable(ID=0,pos=(200,0,14.5),ptm=1,tu=1,ptw=1,col=ptco)
	o.ObjType_Movable(ID=0,pos=(200,0,16),ptm=1,tu=0,ptw=1,col=ptco)
	o.spw_block(ID=2,p=(200,blh,17.5),vx=[1,2],col=block_col)
	mt.crate_plane(ID=1,POS=(200-.32,box_wtr,19.64),CNT=[1,2])
	mt.crate_plane(ID=11,POS=(200-.32,box_wtr,20.5),CNT=[1,1])
	mt.crate_plane(ID=11,POS=(200,box_wtr,20.5),CNT=[1,14])
	o.spw_block(ID=2,p=(200,blh,26),vx=[1,1],col=block_col)
	mt.crate_plane(ID=2,POS=(200,box_wtr,28),CNT=[1,2])
	c.spawn(ID=3,p=(200.8,-.1+.2,8))
	c.spawn(ID=3,p=(200.8,-.1+1.85,8))
	c.spawn(ID=3,p=(200,box_wtr,29.5))
	c.spawn(ID=4,p=(200,box_wtr,31))
	c.spawn(ID=1,p=(200-1,box_wtr,31))
	c.spawn(ID=1,p=(200-1,box_wtr,32.5))
	c.spawn(ID=1,p=(200-1,box_wtr,34))
	c.spawn(ID=3,p=(200,box_wtr,34))
	mt.box_quad_mixxed(ID=(11,12),POS=(200+1,box_wtr,34))
	mt.box_quad_mixxed(ID=(1,11),POS=(200+1,box_wtr,35.5))
	mt.box_quad_mixxed(ID=(11,12),POS=(200+1,box_wtr,37.5))
	mt.box_quad_mixxed(ID=(2,1),POS=(200+1,box_wtr,39.5))
	c.spawn(ID=3,p=(200,box_wtr,39.5))
	c.spawn(ID=2,p=(200-1,box_wtr,39.5))
	c.spawn(ID=1,p=(200-1,box_wtr,41))
	c.spawn(ID=11,p=(200-1,box_wtr,42.5))
	c.spawn(ID=9,p=(200,box_wtr,42.5),m=4)
	c.spawn(ID=9,p=(200+.32,box_wtr,42.5),m=5)
	c.spawn(ID=9,p=(200,box_wtr,42.5+.32),m=6)
	c.spawn(ID=9,p=(200+.32,box_wtr,42.5+.32),m=7)
	c.spawn(ID=13,p=(200,box_wtr,44),m=4,l=0)
	c.spawn(ID=13,p=(200,box_wtr,45.5),m=5,l=0)
	c.spawn(ID=13,p=(200,box_wtr,47),m=6,l=0)
	c.spawn(ID=13,p=(200,box_wtr,48.5),m=7,l=0)
	o.ObjType_Floor(ID=1,pos=(200,.2,51),sca=1,rot=(0,90,0),col=color.rgb32(100,100,0))
	mt.box_quad_mixxed(ID=(4,2),POS=(198.7,.24+.16,49.5))
	mt.box_quad_mixxed(ID=(2,4),POS=(198.7,.24+.16+.32,49.5))
	mt.crate_row(ID=2,POS=(199.7,.22+.16,50.3),CNT=3,WAY=2)
	mt.crate_row(ID=1,POS=(199.7+.32,.22+.16,50.3+.32),CNT=4,WAY=2)
	c.spawn(ID=3,p=(201.3,.24+.16,49.4))
	c.spawn(ID=3,p=(201.3,.24+1.85,49.4))
	o.spw_block(ID=2,p=(200,blh,54),vx=[1,1],col=block_col)
	o.spw_block(ID=2,p=(200,blh,62),vx=[2,1],col=block_col)
	o.spw_block(ID=2,p=(200,.2,69),vx=[2,1],col=block_col)
	o.PlatformSpawner(ID=0,pos=(200-1,0,73),wait=2,speed=1,RNG=20)
	o.Waterfall(pos=(200,.2,70),sca=(5,1))
	o.spw_block(ID=2,p=(200-.85*3,.65,70.25),vx=[7,3],col=block_col)
	o.ObjType_Vegetation(ID=6,pos=(202.1,1.1,71.8),sca=1,rot=(0,180,0),col=color.light_gray)
	o.ObjType_Vegetation(ID=6,pos=(198.3,1.1,72),sca=1,rot=(0,180,0),col=color.light_gray)
	mt.crate_row(ID=11,POS=(199.1,.8+.16,70),CNT=6,WAY=1)
	mt.crate_block(ID=14,POS=(200.8,.8+.16,70),CNT=[2,6,2])
	mt.box_quad_mixxed(ID=(1,4),POS=(198,.8+.16,71.1))
	mt.box_quad_mixxed(ID=(2,1),POS=(198,.8+.16+.32,71.1))
	c.spawn(ID=5,p=(200,.8+.16,70.6))
	mt.crate_wall(ID=2,POS=(200.6,-.1+.2,62),CNT=[2,3])
	#wumpa
	mt.wumpa_row(POS=(200,-.1+.3,-2.2),CNT=3,WAY=1)
	mt.wumpa_row(POS=(200,-.1+.3,1),CNT=5,WAY=1)
	mt.wumpa_row(POS=(200,-.1+.3,8),CNT=10,WAY=1)
	mt.wumpa_row(POS=(200,-.1+.3,17.5),CNT=3,WAY=1)
	#npc area
	o.spw_block(ID=2,p=(200-2,blh,35),vx=[1,1],col=block_col)
	o.spw_block(ID=2,p=(200-2,blh,25),vx=[1,1],col=block_col)
	o.spw_block(ID=2,p=(200+1.8,blh,42),vx=[1,1],col=block_col)
	o.spw_block(ID=2,p=(200+1.8,blh,32),vx=[1,1],col=block_col)
	n.spawn(ID=7,POS=(200-1.8,-.1,35))
	n.spawn(ID=7,POS=(200-1.8,-.1,25))
	n.spawn(ID=7,POS=(200+1.8,-.1,42))
	n.spawn(ID=7,POS=(200+1.8,-.1,32))
	ExtraLive(pos=(199,1,62))
	ExtraLive(pos=(199,1,65))
	ExtraLive(pos=(199,1,68))
	o.GemPlatform(pos=(201.8,1,70.7),ID=GEM_VNUM)