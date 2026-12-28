from ursina import Entity,color,time,distance,distance_xz,invoke,BoxCollider,Vec2,Vec3,SpotLight,PointLight,camera,Audio,Text,scene,load_texture
import _core,status,item,sound,animation,player,_loc,settings,npc,ui,danger,random
from effect import WarpVortex,WaterDrips,JungleLeaf
from ursina.shaders import unlit_shader
from ursina.ursinastuff import destroy

an=animation
dg=danger
st=status
sn=sound
cc=_core
LC=_loc

wfc='wireframe_cube'
trn='res/terrain/'
omf='res/objects/'
bgg='res/background/'
b='box'

### OBJECT TYPES #########
##level block platforms ##
block_sca_level={0:.5,1:.5,2:.35,3:.02,4:.03,5:(.5,.8,.5)}
trhs={0:1,1:.985,2:.85,3:.501,4:.75,5:1}
def spw_block(ID,p,vx,ro_y=0,sca=None,col=color.white):
	kg=block_sca_level[ID] if not sca else sca
	for gbx in range(vx[0]):
		for gbz in range(vx[1]):
			ObjType_Block(ID=ID,pos=(p[0]+trhs[ID]*gbx,p[1],p[2]+trhs[ID]*gbz),sca=kg,ro_y=ro_y,col=col)
	del p,vx,ID,gbx,gbz,ro_y,kg,col

mpk={0:f'{omf}l1/block/block',
	1:f'{omf}l2/block/block',
	2:f'{omf}l3/tile/tile',
	3:f'{omf}l4/swr_tile/swr_tile',
	4:f'{omf}l5/block/block',
	5:f'{omf}l7/lab_ptf/lab_ptf',
	6:f'{omf}l7/lab_ptf/lab_ptf_e',
	7:f'{omf}l2/ice_block/ice_block',
	8:'res/terrain/ice_ground'}
class ObjType_Block(Entity):
	def __init__(self,pos,ID,sca=0,ro_y=0,col=color.white,is_slippery=False):
		s=self
		s.vnum=ID
		if ID not in LC.block_textures:
			LC.block_textures[ID]=load_texture(f'{mpk[ID]}.png')
		s.block_tex=LC.block_textures[ID]
		super().__init__(model=f'{mpk[ID]}.obj' if ID != 8 else 'cube',texture=s.block_tex,position=pos,rotation_y=ro_y,scale=sca,color=col,double_sided=bool(ID in (1,3,4)))
		{0:lambda:setattr(s,'collider',b),
		1:lambda:setattr(s,'collider',BoxCollider(s,size=Vec3(2,4,2))),
		2:lambda:setattr(s,'collider',BoxCollider(s,size=Vec3(2.4,1,2.4),center=Vec3(0,-.1,0))),
		3:lambda:setattr(s,'collider',BoxCollider(s,size=Vec3(25,4,25))),
		4:lambda:setattr(s,'collider',BoxCollider(s,center=Vec3(0,-7.5,0),size=(25,15,25))),
		5:lambda:setattr(s,'collider',b),
		6:lambda:setattr(s,'collider',b),
		7:lambda:setattr(s,'collider',b),
		8:lambda:setattr(s,'collider',b)}[ID]()
		s.is_slippery=is_slippery
		if ID in (3,5):
			s.matr='metal'
		if ID in (5,6) and s.y > 4:
			#level 7 temp height fixx landing
			s.scale_y=1.2
		if s.collider:
			s.collider.visible=settings.debg_hitbox
		del pos,sca,ro_y,ID,s,col

##platforms with dyncamic move func
class ObjType_Movable(Entity):
	def __init__(self,pos,ptm,ID,pts=.5,ptw=3,rng=1,tu=0,drc=0,col=color.light_gray,UL=False):
		if drc > 1:
			drc=1
		s=self
		super().__init__(position=pos,name='mptf',scale=(.75,1,.75),rotation_y=180)
		s.collider=BoxCollider(s,center=Vec3(0,-.5,0))
		s.collider.visible=settings.debg_hitbox
		an.set_memory_glb_value(s,fps=0,sca=.001 if ID != 2 else (.001,.00075,.001),model={0:f'{omf}l1/moss_platform/moss_platform.glb',1:f'{omf}l2/snow_platform/snow_platform.glb',2:f'{omf}l7/space_platform/space_platform.glb'}[ID])
		an.set_glb_color(s,col=col,UNLIT=False,brightness=1.25)
		s.target_pos=(s.x-rng,s.x+rng)
		if drc == 1:
			s.target_pos=(s.z-rng,s.z+rng)
		s.way_direc='x' if drc == 0 else 'z'
		s.is_sfc=bool(tu == 0)
		s.spawn_pos=pos
		s.ptf_speed=pts
		s.ptf_range=rng
		s.ptf_wait=ptw
		s.ptf_slp=ptw
		s.mv_drc=drc
		s.ptf_mv=ptm
		s.turn=tu
		s.vnum=ID
		if ID == 2:
			s.matr='metal'
		del pos,ptm,ID,pts,ptw,rng,tu,col,UL,s,drc
	def ptf_move(self):
		s=self
		if s.ptf_wait > 0:
			s.ptf_wait-=time.dt
			return
		pxz=getattr(s,s.way_direc)
		ddc=abs(pxz-s.target_pos[s.turn])
		if ddc < .01:
			s.turn=1 if s.turn == 0 else 0
			s.ptf_wait=s.ptf_slp
		tps=time.dt*s.ptf_speed
		setattr(s,s.way_direc,max(pxz-tps,s.target_pos[0] if s.turn == 0 else min(pxz+tps,s.target_pos[1])))
	def mv_player(self):
		if self.ptf_mv < 2:
			return
		LC.ACTOR.position=(self.x,LC.ACTOR.y,self.z)
	def dive(self):
		s=self
		if s.is_sfc:
			s.y-=time.dt*4
			if s.y <= s.spawn_pos[1]-.5:
				s.y=s.spawn_pos[1]-.5
				s.is_sfc=False
				s.ptf_wait=s.ptf_slp
				if distance(s,LC.ACTOR) < 6 and s.vnum == 0:
					sn.obj_audio(ID=6)
			return
		s.y+=time.dt*4
		if s.y >= s.spawn_pos[1]:
			s.y=s.spawn_pos[1]
			s.is_sfc=True
			s.ptf_wait=s.ptf_slp
			if distance(s,LC.ACTOR) < 6 and s.vnum == 0:
				sn.pc_audio(ID=10)
	def ptf_oneshot(self):
		s=self
		spt=time.dt*s.ptf_speed
		s.z-=spt
		if s.z <= s.spawn_pos[2]-s.ptf_range:
			s.y-=time.dt
			if s.y <= s.spawn_pos[1]-1:
				destroy(s)
	def update(self):
		if st.gproc() or self.ptf_mv == 0:
			return
		s=self
		if s.ptf_mv == 3:
			s.ptf_oneshot()
			return
		if s.ptf_mv == 1:
			s.ptf_wait=max(s.ptf_wait-time.dt,0)
			if s.ptf_wait <= 0:
				s.dive()
			return
		if s.ptf_mv == 2:
			s.ptf_wait=max(s.ptf_wait-time.dt,0)
			if s.ptf_wait <= 0:
				s.ptf_move()

###########################
##level side wall scenes ##
def spawn_ice_wall(pos,cnt,d):
	for icew in range(cnt):
		ObjType_Scene(ID=2,pos=(pos[0],pos[1],pos[2]+icew*9.2),ro_y={0:180,1:0}[d],sca=(.5,.6,.6),col=color.white)
	del pos,cnt,d,icew

sds={0:'l1/grass_side/grass_side',
	1:'l1/multi_tree/multi_tree',
	2:'l2/snow_side_hill/snow_side_hill',
	3:'l3/river_side_wall/wall_right',
	4:'l3/river_side_wall/wall_left',
	5:'l3/bonus_scn/bonus_scn',
	6:'l4/tunnel/tunnel',
	7:'l4/escape/escape',
	8:'l4/swr_ring/swr_ring',
	9:'l5/ruins_scn/ruins_scn',
	10:'l6/wall_side/0',
	11:'l6/wall_side/1',
	12:'l6/side_hills/side_hills_single',
	13:'l6/side_hills/side_hills_multi',
	14:'l2/ice_tunnel/ice_tunnel'}
class ObjType_Scene(Entity):
	def __init__(self,pos,sca,ID,ro_y=0,typ=0,col=color.light_gray):
		s=self
		s.vnum=ID
		super().__init__(position=pos,scale=sca,rotation_y=ro_y,color=col)
		an.set_memory_glb_value(s,fps=0,sca=sca,model=f'{omf}{sds[ID]}.glb')
		an.set_glb_color(s,col=col,UNLIT=False if ID in (3,4) else True,brightness=1.5)
		if ID in (3,4):
			cc.fix_glb_depth(s)
		if ID == 7 and typ == 1:
			dg.SewerGlowIron(pos=(s.x,s.y+.2,s.z+2.5),sca=(10,.01,10))
			an.set_glb_color(s,col=color.rgb32(255,50,0),UNLIT=False,brightness=1.5)
		del pos,sca,ID,ro_y,col,typ,s

######################
##level front walls ##
smd={0:'l1/turtle_wall/turtle_wall',
	1:'l2/snow_wall/snow_wall',
	2:'l4/swr_wall/swr_wall',#check walls
	3:'l5/broken_wall/broken_wall',
	4:'l6/stone_wall/stone_wall',
	5:'l6/bonus_wall/bonus_wall',
	6:'l7/lab_bgs/lab_bgs',
	7:'l8/polar_hills/polar_hills'}#check walls
class ObjType_Wall(Entity):
	def __init__(self,ID,pos,sca,ro_y=0,col=color.white):
		s=self
		s.vnum=ID
		super().__init__(position=pos,scale=sca,rotation=(0,ro_y,0),color=col)
		an.set_memory_glb_value(s,fps=0,sca=sca,model=f'{omf}{smd[ID]}.glb')
		an.set_glb_color(s,col=col,UNLIT=False if ID != 7 else True)
		del ID,pos,sca,ro_y,col

############################
##level tree's, mushrooms ##
trk={0:'l1/bush2d/bush2d',
	1:'l1/bush/bush',
	2:'l1/aloe_vera/aloe_vera',
	3:'l1/mushroom_single/mushroom_single',
	4:'l1/mushroom_multi/mushroom_multi',
	5:'l6/mushroom_flat/mushroom_flat',
	6:'l1/tree_single/tree_single'}
class ObjType_Vegetation(Entity):
	def __init__(self,ID,pos,sca,rot,col=color.white,UL=True):
		self.vnum=ID
		super().__init__(position=pos,scale=sca,rotation=rot)
		if ID == 6:
			HitBox(pos=pos,sca=(1,5,1))
		if ID == 0:
			self.model='quad'
			self.texture=f'{omf}{trk[ID]}.png'
		else:
			an.set_memory_glb_value(self,fps=0,sca=sca,model=f'{omf}{trk[ID]}.glb')
			an.set_glb_color(self,col=col,UNLIT=UL,brightness=1.5)
		del pos,sca,rot,col,UL


######################
##various level decorations ##
def pillar_twin(p):
	ObjType_Deco(ID=0,sca=.45,col=color.rgb32(120,150,250),rot=(0,45,0),pos=(p[0],p[1],p[2]))
	ObjType_Deco(ID=0,sca=.45,col=color.rgb32(120,150,250),rot=(0,45,0),pos=(p[0]+1.5,p[1],p[2]))
	del p

dms={0:'l2/pillar/pillar',
	1:'l2/ice_crystal/ice_crystal',
	2:'l2/ice_piece/ice_piece',
	3:'l2/ice_shard/ice_shard',
	4:'l3/cobblestone_ground/cobblestone_ground',
	5:'l4/swr_dmg_pipe/swr_dmg_pipe',
	6:'l4/swr_drain/swr_drain',
	7:'l4/swr_drain_big/swr_drain_big',
	8:'l6/stone_board/stone_board',
	9:'l7/lab_pipe/lab_pipe',
	10:'l7/boiler/boiler',
	11:'l8/polar_sky/polar_sky',
	12:'l2/ice_ceiling/ice_ceiling'}
class ObjType_Deco(Entity):#UL=unlit Flag, htb=HitBox
	def __init__(self,ID,pos,sca,rot,col=color.white,UL=False,htb=False):
		s=self
		s.vnum=ID
		super().__init__(position=pos,scale=sca,rotation=rot)
		an.set_memory_glb_value(s,fps=0,sca=sca,model=f'{omf}{dms[ID]}.glb')
		an.set_glb_color(s,col=col,UNLIT=UL,brightness=1.5)
		if ID == 0:
			if st.level_index == 2:
				HitBox(pos=(pos[0],pos[1]+4.9,pos[2]),sca=(.5,10,.5))
				ObjType_Deco(ID=1,pos=(s.x,s.y+1.1,s.z+.075),sca=.175,rot=(0,45,0),col=col)
		if ID in (6,7):
			{6:lambda:WaterDrips(pos=(s.x,s.y-.8,s.z-.1),sca=(.9,.4),rot=(0,0,90)),7:lambda:WaterDrips(pos=(s.x,s.y-.2,s.z-.5),sca=(.9,.4),rot=(0,0,90))}[ID]()
		if htb:
			s.collider=b
		del ID,pos,sca,rot,col,htb


####################
##level corridors ##
cor={0:'l1/turtle_corridor/turtle_corridor',
	1:'l5/ruin_corridor/ruin_corridor'}
class ObjType_Corridor(Entity):
	def __init__(self,ID,pos,rot=(0,90,0),col=color.light_gray):
		s=self
		s.vnum=ID
		super().__init__(position=pos,rotation=rot)
		an.set_memory_glb_value(s,fps=0,sca=.09 if ID == 0 else .03,model=f'{omf}{cor[ID]}.glb')
		an.set_glb_color(s,col=col,UNLIT=True,brightness=1.5)
		if s.vnum == 0:
			HitBox(sca=(3,3,2.2),pos=(s.x+2.3,s.y,s.z))
			HitBox(sca=(3,3,2.2),pos=(s.x-2.3,s.y,s.z))
			HitBox(sca=(3,3,2.2),pos=(s.x,s.y+3,s.z))
			IndoorZone(pos=(s.x,s.y+1.6,s.z),sca=3)
			if st.level_index == 8:
				an.set_glb_color(s,col=color.rgb32(0,100,160),UNLIT=False,brightness=1.5)
			return
		if s.vnum == 1:
			dg.FireTrap(pos=(s.x-1.28,s.y+1.08,s.z+.675))
			dg.FireTrap(pos=(s.x+1.28,s.y+1.08,s.z+.675))
			IndoorZone(pos=(s.x,s.y,s.z),sca=3)
			HitBox(pos=(s.x,s.y-.5,s.z),sca=(3,1,1))
			HitBox(pos=(s.x,s.y-.5,s.z+1),sca=(3,1,1))
			HitBox(pos=(s.x,s.y-.5,s.z-1),sca=(3,1,1))
			for pvb in ((s.x-1.4,s.y+1,s.z),(s.x+1.4,s.y+1,s.z)):
				HitBox(pos=pvb,sca=(.5,2,3))
			del pvb
		del ID,pos,rot,col,s

#################
##level Grounds##
def multi_ice_floor(pos,cnt,col=color.light_gray):
	for ifx in range(cnt[0]):
		for ifz in range(cnt[1]):
			ObjType_Block(ID=8,pos=(pos[0]+ifx,pos[1],pos[2]+ifz),sca=(1,2,1),col=col,is_slippery=True)
	del pos,cnt,ifx,ifz,col

flr={0:'l1/grass_flat_floor/grass_flat_floor',
	1:'l3/wood_stage/wood_stage',
	2:'l3/water_big_tile/water_big_tile',
	3:'l3/wt_tree/wt_tree',
	4:None,#l3 mushroom floor
	5:'l4/sewer_floor/sewer_floor',
	6:'l5/ruin_tower/ruin_tower',
	7:'l6/frozen_floor/frozen_floor',
	8:'l6/dirt_floor/dirt_floor',
	9:'l6/stone_ground/stone_ground',
	10:'l6/snow_dirt_floor/snow_dirt_floor',
	11:'l4/sewer_stage/sewer_stage'}
class ObjType_Floor(Entity):
	def __init__(self,ID,pos,sca,rot=(0,0,0),col=color.white):
		s=self
		s.vnum=ID
		super().__init__(position=pos,scale=sca,rotation=rot,color=col)
		an.set_memory_glb_value(s,fps=0,sca=.09 if ID == 0 else .03,model=f'{omf}{flr[ID]}.glb')
		an.set_glb_color(s,col=col,UNLIT=True,brightness=1.5)
		if ID == 0:
			s.scale=4
			HitBox(pos=(s.x,s.y-.5,s.z),sca=(2.2,1,.6))
		if ID == 1:
			HitBox(pos=(s.x,s.y-.46,s.z-1.5),sca=(4.2,1,1.2))
			HitBox(pos=(s.x,s.y-.46,s.z+.2),sca=(1.2,1,2.3))
		if ID == 2:
			HitBox(pos=(s.x,s.y,s.z),sca=(2.2,.5,2.2))
		if ID == 3:
			HitBox(pos=(s.x+.1,s.y+2.15,s.z-1.1),sca=(1.3,.5,.5))
			HitBox(pos=(s.x,s.y+3,s.z-.6),sca=(1,7,.5))
		if ID in (5,11):
			HitBox(pos=(s.x,(s.y-.2 if ID == 5 else s.y-1),s.z),sca=(2.5,.5,5) if ID == 5 else (4,1,5))
			s.matr='metal'
		if ID == 6:
			HitBox(pos=(s.x,s.y+.4,s.z+.9),sca=(1.7,.5,.3))
			HitBox(pos=(s.x,s.y-.5,s.z),sca=(1.75,1,1.75))
			HitBox(pos=(s.x+.9,s.y+.4,s.z) if sca == (-1,1,1) else (s.x-.9,s.y+.4,s.z),sca=(.3,.5,1.7))
		if ID in (7,8):
			s.scale=(18,18,22)
			HitBox(pos=(s.x,s.y+1.15,s.z),sca=(2.75,1,2.25))
		if ID == 9:
			s.scale=(13,9,10)
			HitBox(pos=(s.x,s.y,s.z),sca=(2,1,.5))
		if ID == 10:
			s.scale=18
			HitBox(pos=(s.x,s.y-.5,s.z),sca=(2.25,1,2.25))
		del ID,pos,sca,rot,col,s

#####################
##level background ##
bpb={0:'warp_room.png',1:'jungle.png',2:'island.jpg',3:'ruin.jpg',4:'polar.png'}
class ObjType_Background(Entity):
	def __init__(self,ID,pos,sca,txa,col=color.white,UL=False):
		s=self
		s.vnum=ID
		if ID not in LC.background_textures:
			LC.background_textures[ID]=load_texture(bgg+bpb[ID])
		super().__init__(model='quad',texture=LC.background_textures[ID],position=pos,scale=sca,color=col)
		if ID == 3:
			s.texture_scale=txa
			s.orginal_x,s.orginal_y=s.x,s.y
			s.spawn_y=s.y
			s.bonus_y=-70
		if UL:
			s.unlit=False
			s.shader=unlit_shader
			s.texture_scale=txa
		del ID,pos,sca,col,txa,UL,s
	def update(self):
		s=self
		if s.vnum != 3:
			return
		if st.bonus_round:
			s.y=s.bonus_y
			return
		if s.y != s.spawn_y:
			s.y=s.spawn_y

################
##level water ##
class ObjType_Water(Entity):
	def __init__(self,pos,sca,spd,rot,al=0,txs=(1,1),col=color.white,rev=False,UL=False):
		s=self
		super().__init__(model='plane',texture=LC.wtr_texture[0],texture_scale=txs,position=pos,scale=(sca[0],.1,sca[1]),rotation=rot,color=col,alpha=al)
		dg.WaterHit(p=(s.x,s.y-.1,s.z),sc=sca)
		s.max_frm=int(len(LC.wtr_texture))-1+.99
		s.frm=a.max_frm+.999 if rev else 0
		s.reverse=rev
		s.speed=spd
		s.frozen=bool(s.max_frm == 0 or spd == 0)
		if UL:
			s.unlit=False
		del pos,sca,spd,rot,al,txs,col,rev,UL
	def refr_texture(self):
		s=self
		cc.set_instance_texture(s,LC.wtr_texture[int(s.frm)])
		if s.reverse:
			s.frm=max(s.frm-time.dt*s.speed,0)
			if s.frm <= 0:
				s.frm=s.max_frm
			return
		cc.incr_frm(s,s.speed)
	def update(self):
		s=self
		if st.gproc() or s.frozen or (s.y < -15 and not st.bonus_round) or (s.x > 190 and not st.death_route):
			return
		if st.wtr_dist(s,LC.ACTOR):
			s.refr_texture()


#####################
## level 1 objects ##
class SwampBorder(Entity):
	def __init__(self,pos,sca):
		super().__init__(model='cube',texture='res/terrain/bricks.png',position=pos,scale=(sca[0],sca[1]))
		del pos,sca

#####################
## level 2 objects ##
def plank_bridge(pos,typ,cnt,ro_y,DST):
	for wP in range(cnt):
		if ro_y in (-90,90):
			Plank(pos=(pos[0]+wP*DST,pos[1],pos[2]),ro_y=ro_y,typ=typ)
		else:
			Plank(pos=(pos[0],pos[1],pos[2]+wP*DST),ro_y=ro_y,typ=typ)
	del pos,typ,cnt,ro_y,DST,wP

class Plank(Entity):
	def __init__(self,pos,typ,ro_y):
		s=self
		super().__init__(name='plnk',scale=.5,position=pos,rotation=(0,ro_y+90,0),color=color.orange)
		an.set_memory_glb_value(s,fps=0,sca=.002,model=f'{omf}l2/plank/plank.glb')
		an.set_glb_color(s,col=color.white if typ == 0 else color.light_gray,UNLIT=True,brightness=1.5)
		s.collider=BoxCollider(s,size=(1,.5,1.8),center=Vec3(0,-.1,0))
		s.collider.visible=settings.debg_hitbox
		s.spawn_pos=s.position
		s.typ=typ
		if typ == 1:
			s.color=color.rgb32(200,255,255)
			s.is_touched=False
			s.is_reset=False
			s.falling=False
			s.tme=0
		del pos,typ,ro_y,s
	def reset_status(self):
		s=self
		s.is_touched=False
		s.is_reset=False
		s.falling=False
		s.visible=True
		s.position=s.spawn_pos
		s.collision=True
	def pl_touch(self):
		if not self.is_touched:
			self.is_touched=True
	def refr_function(self):
		s=self
		s.tme+=time.dt
		if s.tme > 1.5:
			s.tme=0
			s.falling=True
			s.collision=False
			sn.crate_audio(ID=2,pit=.8)
	def fall_down(self):
		s=self
		if s.y > s.spawn_pos[1]-3:
			s.y-=time.dt*4
			return
		s.visible=False
		s.is_reset=True
	def update(self):
		if st.gproc() or self.typ == 0:
			return
		s=self
		if s.is_reset:
			s.tme+=time.dt
			if s.tme > 5:
				s.tme=0
				s.reset_status()
			return
		if s.falling:
			s.fall_down()
		if s.is_touched:
			s.refr_function()

class Ropes(Entity):
	def __init__(self,pos,le):
		s=self
		if not LC.rope_texture:
			LC.rope_texture=load_texture(f'{omf}l2/rope/rope_pce.png')
		super().__init__(model='cube',scale=(.03,.03,le),name='snrp',texture=LC.rope_texture,position=pos,texture_scale=(1,le*8),origin_z=-.5)
		s.dup=Entity(model='cube',scale=s.scale,name=s.name,position=(s.x+.95,s.y,s.z),texture=LC.rope_texture,texture_scale=(1,le*8),origin_z=s.origin_z)
		del pos,le,s

#####################
## leve 3 objects ###
class WaterFlow(Entity):
	def __init__(self,pos,sca):
		s=self
		if not LC.water_flow_texture:
			LC.water_flow_texture=load_texture(f'{omf}l3/water_flow/water_flow.png')
		super().__init__(model='plane',texture=LC.water_flow_texture,position=pos,scale=(sca[0],0,sca[1]),color=color.white,alpha=.75)
		dg.WaterHit(p=(s.x,s.y-.1,s.z),sc=sca)
		s.texture_scale=(1,sca[1]/16)
		s.speed=.1
		del pos,sca,s
	def update(self):
		if st.gproc():
			return
		self.texture_offset+=Vec2(0,time.dt*self.speed)

class Waterfall(Entity):
	def __init__(self,pos,sca):
		s=self
		if len(LC.wtf_texture) <= 0:
			LC.wtf_texture=[load_texture(f'res/objects/l3/water_fall/waterf{cbx}.png') for cbx in range(31+1)]
		super().__init__(model='quad',texture=LC.wtf_texture[0],position=pos,scale=(sca[0],sca[1]),texture_scale=(sca[0],1))
		WaterFoam(pos=(s.x,s.y-.49,s.z-.5),sc_x=5)
		WaterFoam(pos=(s.x,s.y+.501,s.z+.49),sc_x=5,rev=True)
		s.max_frm=len(LC.wtf_texture)-1+.99
		s.spd=10
		s.frm=0
		del pos,sca,s
	def update(self):
		if st.gproc():
			return
		s=self
		cc.set_instance_texture(s,LC.wtf_texture[int(s.frm)])
		cc.incr_frm(s,s.spd)

class WaterFoam(Entity):
	def __init__(self,pos,sc_x,al=1,rev=False):
		s=self
		if len(LC.wff_texture) <= 0:#water foam l3
			LC.wff_texture=[load_texture(f'res/objects/l3/water_foam/foam{cbx}.png') for cbx in range(15+1)]
		super().__init__(model='plane',texture=LC.wff_texture[0],position=pos,rotation=(0,0,0),scale=(sc_x,1),texture_scale=(sc_x,1),alpha=al)
		s.max_frm=len(LC.wff_texture)-1+.99
		s.frm=s.max_frm if rev else 0
		s.reverse=rev
		s.spd=6
		if rev:
			s.color=color.rgb32(210,210,210)
			s.rotation=(0,180,0)
		del pos,sc_x,al,rev,s
	def decrase_frame(self):
		s=self
		s.frm-=time.dt*s.spd
		if s.frm <= 0:
			s.frm=s.max_frm
	def update(self):
		if st.gproc():
			return
		s=self
		cc.set_instance_texture(s,LC.wff_texture[int(s.frm)])
		if s.reverse:
			s.decrase_frame()
			return
		cc.incr_frm(s,s.spd)

#####################
## level 4 objects ##
class SwimPlatform(Entity):
	def __init__(self,pos):
		s=self
		super().__init__(position=pos,name='swpt',scale=.5)
		s.collider=BoxCollider(s,center=Vec3(0,0,0),size=(1.25,.5,1.25))
		an.set_memory_glb_value(s,fps=0,sca=.0012,model=f'{omf}l4/swr_platform/swr_platform.glb')
		an.set_glb_color(s,col=color.white,UNLIT=True,brightness=1.5)
		s.collider.visible=settings.debg_hitbox
		s.active=False
		s.p_snd=False
		s.matr='metal'
		s.spawn_y=s.y
		s.tme=0
		del pos
	def refr_func(self):
		s=self
		if s.y > s.spawn_y-.3:
			s.y-=time.dt
			return
		if s.active:
			s.active=False
			s.tme=0
	def reset_pos(self):
		s=self
		if s.y < s.spawn_y:
			if s.tme < 2:
				s.tme+=time.dt
				return
			s.y+=time.dt
			return
		if s.tme > 0 and not s.active:
			s.tme=0
			s.collider=BoxCollider(s,center=Vec3(0,0,0),size=(1.25,.5,1.25))
			s.p_snd=False
	def update(self):
		if st.gproc():
			return
		s=self
		if s.active:
			s.tme+=time.dt
			if s.tme > 1:
				if not s.p_snd:
					s.p_snd=True
					s.collider=None
					sn.pc_audio(ID=10)
					return
				s.refr_func()
			return
		s.reset_pos()

class SewerSimpleWall(Entity):
	def __init__(self,pos,sca,col):
		super().__init__(model='quad',texture='res/terrain/sewer_tiles.png',scale=sca,position=pos,texture_scale=(sca[0],sca[1]),color=col)
		del pos,sca,col

#####################
## level 5 objects ##
class LoosePlatform(Entity):
	def __init__(self,pos,t):
		s=self
		if t > 1:
			t=1
		super().__init__(name='loos',scale=.6,position=pos,rotation_y=90)
		an.set_memory_glb_value(s,fps=16,sca=.0012,model=f'{omf}l5/loose_ptf/{t}.glb')
		an.set_glb_color(s,col=color.white,UNLIT=True,brightness=3)
		s.collider=BoxCollider(s,center=Vec3(0,-.5,0))
		s.collider.visible=settings.debg_hitbox
		s.collapsed=False
		s.active=False
		s.tme=0
		s.typ=t
		del pos,t
	def refr_ptf(self,mode):
		s=self
		if mode == 0:
			s.new_index+=time.dt*s.fps
			if s.new_index >= len(s.frames):
				s.new_index=len(s.frames)-1
				s.active=False
				s.collapsed=True
				return
			an.set_glb_frame(s)
			return
		if s.new_index > 0:
			s.new_index-=time.dt*s.fps
			if s.new_index <= 0:
				s.new_index=0
				return
			an.set_glb_frame(s)
			return
		s.new_index=0
		s.collision=True
		s.collapsed=False
		s.tme=0
	def pl_touch(self):
		if not self.active:
			self.active=True
			sn.obj_audio(ID=18)
	def collapse_floor(self):
		s=self
		s.tme+=time.dt
		if s.tme > 1:
			s.tme=0
			sn.obj_audio(ID=19)
			s.collision=False
		s.refr_ptf(0)
	def repair_floor(self):
		s=self
		s.tme+=time.dt
		if s.tme >= 3:
			s.refr_ptf(1)
	def update(self):
		if st.gproc():
			return
		s=self
		if s.active and not s.collapsed:
			s.collapse_floor()
			return
		if s.collapsed:
			s.repair_floor()

#####################
## level 7 objects ##
class PistonPlatform(Entity):
	def __init__(self,pos,spd,pa):
		s=self
		super().__init__(name='pipf',position=pos,scale=.4,rotation_y=180)
		s.collider=BoxCollider(s,size=Vec3(1.8,4,1.8),center=Vec3(0,3.1,0))
		an.set_memory_glb_value(s,fps=0,sca=.0025,model=f'{omf}l7/piston/piston.glb')
		an.set_glb_color(s,col=color.white,UNLIT=True,brightness=1.25)
		s.collider.visible=settings.debg_hitbox
		s.matr='metal'
		s.spw_y=s.y
		s.mvsp=spd
		s.wait=0
		s.stat=0
		s.wt=pa
		del pos,spd,pa
	def mv_down(self):
		s=self
		if s.y > s.spw_y-1.7:
			s.y-=time.dt*s.mvsp*2.5
			return
		s.wait=s.wt
		s.stat=1
		if distance(s,LC.ACTOR) < 8:
			sn.obj_audio(ID=11,pit=.5)
	def mv_up(self):
		s=self
		if s.y < s.spw_y:
			s.y+=time.dt*s.mvsp
			return
		s.wait=s.wt*2
		s.stat=0
		if distance(s,LC.ACTOR) < 8:
			sn.obj_audio(ID=11,pit=.8)
	def update(self):
		if st.gproc():
			return
		s=self
		s.wait=max(s.wait-time.dt,0)
		if s.wait <= 0:
			if s.stat == 0:
				s.mv_down()
				return
			s.mv_up()


###################
## logic objects ##
class CrateScore(Entity):## level reward
	def __init__(self,pos):
		s=self
		super().__init__(model='res/box/box0.obj',texture=LC.box_texture_info[1],scale=.18,position=pos,origin_y=.5,unlit=False,color=color.light_gray,alpha=.4)
		s.cc_text=Text(parent=scene,position=(s.x-.2,s.y,s.z),name=s.name,text=None,font=ui._fnt,color=color.rgb32(255,255,100),scale=10,unlit=False)
		del pos,s
	def refr_function(self):
		self.cc_text.text=f'{st.crate_count}/{st.crates_in_level}'
		self.rotation_y-=120*time.dt
	def spawn_gemstone(self):
		s=self
		item.GemStone(pos=(s.x,s.y-.3,s.z),ID=0)
		sn.ui_audio(ID=4)
		destroy(s.cc_text)
		destroy(s)
	def update(self):
		if st.gproc():
			return
		s=self
		if st.crate_count >= st.crates_in_level:
			s.spawn_gemstone()
			return
		dv=LC.C_GEM and distance(s,LC.C_GEM) < .5
		s.cc_text.visible=not(dv or st.relic_challange)
		s.visible=not(dv or st.relic_challange)
		if s.visible:
			s.refr_function()

class StartRoom(Entity):##game spawn point
	def __init__(self,pos,col=color.white):
		s=self
		super().__init__(name='strm',position=pos,scale=(.07,.07,.08),rotation=(0,90))
		an.set_memory_glb_value(s,fps=0,sca=(1,1.1,1),model=f'{omf}ev/level_start_room/level_start_room.glb')
		an.set_glb_color(s,col=color.white if st.level_index != 8 else color.gray,UNLIT=True,brightness=1.25)
		HitBox(pos=(s.x,s.y+.6,s.z-.2),sca=(1.7,.5,1.7))#floor 0
		HitBox(pos=(s.x,s.y+.2,s.z+1.7),sca=(2,.5,2))#floor 1
		HitBox(pos=(s.x-1,s.y+1.5,s.z),sca=(.4,13,6))#wall left
		HitBox(pos=(s.x+1,s.y+1.5,s.z),sca=(.4,13,6))#wall right
		HitBox(pos=(s.x,s.y+1.5,s.z-1),sca=(5,13,.6))#back wall
		HitBox(pos=(s.x,s.y+2.6,s.z-.2),sca=(6,1,6))#curtain
		Entity(model='plane',name=s.name,position=(s.x,s.y+0.01,s.z),color=color.black,scale=3)
		Entity(model='quad',name=s.name,color=color.black,scale=(6,.5),position=(s.x,s.y+2.3,s.z+2.4))
		RoomDoor(pos=(s.x,s.y+.2,s.z+2.3))
		player.CrashB(pos=(s.x,s.y+.85,s.z-.1))
		if st.aku_hit > 0:
			npc.AkuAkuMask(pos=(s.x-.3,s.y+1,s.z+.5))
		st.checkpoint=(s.x,s.y+2,s.z)
		camera.position=(s.x,s.y+2,s.z-3)
		IndoorZone(pos=(s.x,s.y+1.5,s.z),sca=(3,2,7))
		if st.level_index in (1,3):
			JungleLeaf(pos=(s.x,s.y+5,s.z),sca=.8,typ=1,col=color.green)
		if st.level_index == 5:
			s.color=color.rgb32(120,120,120)
			s.unlit=False
		if st.level_index == 8:
			s.color=color.rgb32(60,60,60)
			s.unlit=False
		del pos,col,s

class EndRoom(Entity):## finish level
	def __init__(self,pos,c):
		s=self
		super().__init__(position=pos,scale=.025,name='enrm',rotation=(0,90,0))
		an.set_memory_glb_value(s,fps=0,sca=1,model=f'{omf}ev/level_end_room/level_end_room.glb')
		an.set_glb_color(s,col=color.white if st.level_index != 8 else color.gray,UNLIT=True,brightness=1.25)
		Entity(model='plane',name=s.name,color=color.black,scale=(4,1,16),position=(s.x+1,s.y-1.8,s.z+3))#curtain
		HitBox(sca=(4,1,16),pos=(s.x+1,s.y-2,s.z+3))#floor
		HitBox(sca=(.5,3,16.5),pos=(s.x,s.y+.2,s.z+3))#wall L
		HitBox(sca=(.5,3,16.5),pos=(s.x+2,s.y+.2,s.z+3))#wall R
		HitBox(sca=(5,3,.5),pos=(s.x+.1,s.y+.2,s.z+9))#back
		HitBox(sca=(6,1,2.5),pos=(s.x+1,s.y-1.85,s.z+.45))#pod1
		HitBox(sca=(.85,1,.85),pos=(s.x+1.075,s.y-1.65,s.z+.3))#pod2
		HitBox(sca=(1.6,1,1),pos=(s.x+1.1,s.y-1.51,s.z+6.5))#pod3
		IndoorZone(pos=(s.x+1,s.y-.15,s.z+1),sca=(5,2,12))
		LevelFinish(p=(s.x+1.1,s.y-1.1,s.z+7))
		RoomDoor(pos=(s.x+1.1,s.y-1.5,s.z-4.78))
		if s.x < 180:
			LC.gem_pod_position=(s.x+1.1,s.y-.9,s.z)
		if st.level_index != 5:
			BlackWallBorder(pos=(s.x,s.y-10,s.z+10),sca=(14,20))
		if st.crates_in_level > 0 and not st.level_index in st.CLEAR_GEM:
			if s.x < 180:# pos_x 190 is death zone in lv 5
				CrateScore(pos=(s.x+1.1,s.y-.7,s.z))
		del pos,c

class RoomDoor(Entity):## door for start and end room
	def __init__(self,pos):
		s=self
		s.idf='mo'
		super().__init__(name='rmdr',position=pos,scale=.5,collider=b,color=color.light_gray)
		s.door_part=Entity(position=(s.x,s.y+.1,s.z),scale=.5,name=s.name,collider=b)
		an.set_memory_glb_value(s,fps=20,sca=.002,model=f'{omf}ev/room_gate/door0.glb')
		an.set_memory_glb_value(s.door_part,fps=20,sca=.002,model=f'{omf}ev/room_gate/door1.glb')
		d_color=color.gray if st.level_index == 8 else color.white
		d_unlit=bool(st.level_index != 8)
		an.set_glb_color(s,col=d_color,UNLIT=d_unlit,brightness=1.5)
		an.set_glb_color(s.door_part,col=d_color,UNLIT=d_unlit,brightness=1.5)
		s.active=False
		del pos
	def door_close(self):
		s=self
		if s.new_index > 0:
			s.new_index-=time.dt*s.fps
			s.door_part.new_index=s.new_index
			if s.new_index <= 0:
				s.door_part.new_index=0
				s.new_index=0
				if s.active:
					s.active=False
					sn.obj_audio(ID=1,pit=.85)
					s.door_part.collider=b
					s.collider=b
		an.set_glb_frame(s.door_part)
		an.set_glb_frame(s)
	def door_open(self):
		s=self
		s.new_index+=time.dt*s.fps
		s.door_part.new_index=s.new_index
		if s.new_index >= len(s.frames):
			s.new_index=3
			if not s.active:
				s.active=True
				s.door_part.collider=None
				s.collider=None
				sn.obj_audio(ID=1)
			return
		an.set_glb_frame(s.door_part)
		an.set_glb_frame(s)
	def update(self):
		if st.gproc():
			return
		s=self
		fvd=distance(s,LC.ACTOR)
		if fvd < 2:
			s.door_open()
		if fvd > 4:
			s.door_close()

class BonusPlatform(Entity):##switch -> bonus round
	def __init__(self,pos,ID=0):
		s=self
		if ID > 1:
			ID=1
		if ID == 1:
			s.matr='metal'
		super().__init__(name='bnpt',position=pos,scale=.5,rotation_y=180)
		s.collider=BoxCollider(s,size=Vec3(2,1,2),center=Vec3(0,-.5,0))
		an.set_memory_glb_value(s,fps=0,sca=.002,model=f'{omf}/ev/bonus_platform/{ID}.glb')
		an.set_glb_color(s,col=color.white,UNLIT=True,brightness=1.5)
		s.collider.visible=settings.debg_hitbox
		s.fixx_y=s.y+.25
		s.start_y=s.y
		s.w_time=0
		del pos,ID
	def refr(self):
		s=self
		s.w_time+=time.dt
		if s.w_time > .5:
			s.w_time=0
			LC.ACTOR.y=s.fixx_y
			LC.ACTOR.freezed=False
	def update(self):
		if st.gproc() or st.death_event:
			return
		s=self
		s.collision=not(st.relic_challange)
		s.visible=not(st.relic_challange)
		if st.bonus_solved:
			destroy(s)
			return
		if LC.ACTOR.freezed and LC.ACTOR.y < s.fixx_y and distance_xz(LC.ACTOR,s) < .3:
			s.refr()

class SkullPlatform(Entity):##switch -> skull route
	def __init__(self,pos,ID):
		if ID > 2:
			ID=2
		s=self
		super().__init__(name='skptf',position=pos,scale=.5,rotation_y=180)
		s.collider=BoxCollider(s,size=Vec3(2,1,2),center=Vec3(0,-.5,0))
		an.set_memory_glb_value(s,fps=0,sca=.002,model=f'{omf}/ev/skull_platform/{ID}.glb',)
		an.set_glb_color(s,col=color.white,UNLIT=True,brightness=1.5)
		if ID == 0:
			s.root.setPos(0,-.15,0)
		s.collider.visible=settings.debg_hitbox
		s.enter_unlock=False
		s.locked=False
		s.fixx_y=s.y+.25
		s.start_y=s.y
		s.w_time=0
		s.typ=ID
		del pos,ID
	def refr(self):
		s=self
		s.w_time+=time.dt
		if s.w_time > .5:
			s.w_time=0
			LC.ACTOR.y=s.fixx_y
			LC.ACTOR.freezed=False
	def update(self):
		if st.gproc() or self.locked or st.death_event:
			return
		s=self
		if st.skull_path_solved and not st.skull_route:
			destroy(s)
			return
		if LC.ACTOR.freezed and LC.ACTOR.y < s.fixx_y and distance_xz(LC.ACTOR,s) < .3:
			s.refr()
			return
		if st.skull_route:
			s.enter_unlock=True
		if s.enter_unlock or st.fails == 0:
			return
		if not s.locked:
			s.locked=True
			SkullPlatformDisabled(pos=s.position)
			destroy(s)

class SkullPlatformDisabled(Entity):##empty platform
	def __init__(self,pos):
		super().__init__(position=pos,scale=.5)
		an.set_memory_glb_value(self,fps=0,sca=.002,model=f'{omf}/ev/skull_platform_disabled/skull_platform_disabled.glb')
		an.set_glb_color(self,col=color.white,UNLIT=True,brightness=1.25)
		del pos

class GemPlatform(Entity):##switch -> gem route
	def __init__(self,pos,ID):
		s=self
		s.active=bool(ID in st.COLOR_GEM or settings.debg)
		super().__init__(name='gmpt',scale=.5,position=pos)
		if not (ID in st.COLOR_GEM or settings.debg):
			GemPlatformDisabled(s.position,ID)
			destroy(s)
			return
		s.collider=BoxCollider(s,size=Vec3(1.5,.5,1.5),center=Vec3(0,-.1,0))
		s.collider.visible=settings.debg_hitbox
		an.set_memory_glb_value(s,fps=0,sca=.002,model=f'{omf}/ev/gem_platform/gem_platform.glb')
		an.set_glb_color(s,col=LC.GEM_PLATFORM_COLOR[ID],UNLIT=True,brightness=1.25)
		s.start_y=s.y
		s.typ=ID
		del pos,ID,s
	def check_collider(self):
		s=self
		if st.relic_challange:
			if s.collision:
				s.collision=False
			return
		if s.active:
			if not s.collision:
				s.collision=True
				s.collider.visible=settings.debg_hitbox
	def update(self):
		if st.gproc():
			return
		s=self
		s.check_collider()
		if st.gem_path_solved or st.relic_challange:
			cc.destroy_entity(s)
			return
		if s.active and not LC.ACTOR.freezed:
			s.rotation_y+=time.dt*20

class GemPlatformDisabled(Entity):
	def __init__(self,pos,ID):
		super().__init__(position=pos,scale=.5)
		an.set_memory_glb_value(self,fps=0,sca=.002,model=f'{omf}/ev/gem_platform_disabled/gem_platform_disabled.glb')
		an.set_glb_color(self,col=LC.GEM_PLATFORM_COLOR[ID],UNLIT=True,brightness=1.25)
		del pos,ID

class PseudoGemPlatform(Entity):##normal gem platforms
	def __init__(self,pos,ID):
		s=self
		s.active=bool(ID in st.COLOR_GEM or settings.debg)
		super().__init__(position=pos,scale=.5)
		an.set_memory_glb_value(s,fps=0,sca=.002,model=f'{omf}/ev/gem_platform/gem_platform.glb')
		an.set_glb_color(s,col=LC.GEM_PLATFORM_COLOR[ID],UNLIT=True,brightness=1.25)
		s.collider=BoxCollider(s,size=Vec3(1.5,.5,1.5),center=Vec3(0,-.1,0))
		s.collider.visible=settings.debg_hitbox
		if not (ID in st.COLOR_GEM or settings.debg):
			GemPlatformDisabled(s.position,ID)
			destroy(s)
			return
		del pos,ID
	def update(self):
		if st.gproc():
			return
		if st.relic_challange:
			if self.visible:
				self.visible=False
				self.collision=False
			return
		if not self.collision:
			self.collision=True
			self.visible=True

##############
## Switches ##
class LevelFinish(Entity):##finish level
	def __init__(self,p):
		s=self
		super().__init__(model=wfc,name='lvfi',collider=b,scale=1,position=p,visible=False)
		WarpVortex(pos=(s.x,s.y+.1,s.z),col=color.orange)
		s.w_audio=Audio('res/snd/obj_portal.wav',volume=0,loop=True)
		LC.lv_fin_pos=(p[0],p[1]+.3,p[2])
		s.refr=.3
		del p
	def update(self):
		s=self
		if st.pause:
			s.w_audio.volume=0
			return
		s.refr=max(s.refr-time.dt,0)
		if s.refr <= 0:
			s.refr=.3
			if s.intersects(LC.ACTOR):
				cc.jmp_lv_fin()
				return
			if (distance(s,LC.ACTOR) < 10):
				nvv=max(0,1-(distance(s,LC.ACTOR)/10))
				s.w_audio.volume=min(1,nvv*settings.SFX_VOLUME)
				return
			s.w_audio.volume=0

class IndoorZone(Entity):##disable rain
	def __init__(self,pos,sca):
		super().__init__(model=wfc,name='indz',scale=sca,position=pos,collider=b,visible=False)
		del pos,sca
	def update(self):
		if self.intersects(LC.ACTOR):
			LC.ACTOR.CMS=3.2
			LC.ACTOR.indoor=.3

class PlatformSpawner(Entity):
	def __init__(self,ID,pos,wait,speed,RNG):
		super().__init__(position=pos)
		self.reset_time=wait
		self.pt_vnum=ID
		self.SPD=speed
		self.RNG=RNG
		self.tme=wait
		del pos,wait,RNG,ID
	def update(self):
		if st.gproc():
			return
		s=self
		s.tme-=time.dt
		if s.tme <= 0:
			s.tme=s.reset_time
			ObjType_Movable(ID=s.pt_vnum,pos=s.position,ptm=3,ptw=0,pts=s.SPD,rng=s.RNG,col=color.rgb32(200,200,200))

####################
## global objects ##
class HitBox(Entity):
	def __init__(self,pos,sca,matr=False):
		super().__init__(model=wfc,position=pos,scale=sca,collider=b,name='htbx',visible=settings.debg_hitbox)
		##visible for development
		if matr:
			if st.level_index in (4,7):
				self.matr='metal'
		del pos,sca,matr

class LightArea(SpotLight):
	def __init__(self,pos,col):
		super().__init__(position=pos,color=col)
		del pos
	def update(self):
		if st.gproc():
			return
		self.position=(LC.ACTOR.x+.5,LC.ACTOR.y+1.5,LC.ACTOR.z+1)

class ObjectLight(PointLight):
	def __init__(self,target,col,pulse=False):
		super().__init__(color=col,eternal=True)
		self.target=target
		self.pulse=pulse
		self.glow_mode=0
	def effect_pulse(self):
		s=self
		ttm=.0015
		if s.glow_mode == 0:
			if s.color[0] <= .7:
				s.glow_mode=1
				return
			s.color=color.rgb(s.color[0]-ttm,s.color[1]-ttm,s.color[2]-ttm)
			return
		if s.color[0] >= 1:
			s.glow_mode=0
			return
		s.color=color.rgb(s.color[0]+ttm,s.color[1]+ttm,s.color[2]+ttm)
	def update(self):
		if st.gproc():
			return
		s=self
		if not s.target or st.LV_CLEAR_PROCESS:
			s.color=color.black
			s.enabled=False
			cc.remove_level_light()
			destroy(s,force_destroy=True)
			return
		s.position=s.target.position
		if s.pulse:
			s.effect_pulse()

class BlackWallBorder(Entity):
	def __init__(self,pos,sca):
		super().__init__(model='quad',position=pos,scale=sca,color=color.black)
		del pos,sca

class InvWall(Entity):
	def __init__(self,pos,sca):
		super().__init__(model=wfc if not settings.debg else 'cube',position=pos,scale=sca,visible=settings.debg_hitbox,collider=b)
		del pos,sca

## Pseudo CrashB in Warp Room
class PseudoPodium(Entity):
	def __init__(self,pos):
		super().__init__(scale=1,rotation_y=180,position=pos)
		an.set_memory_glb_value(self,fps=0,sca=.0035,model=f'res/objects/l1/moss_platform/moss_platform.glb')
		an.set_glb_color(self,col=color.light_gray,UNLIT=False,brightness=1.25)
		del pos

class PseudoCrash(Entity):
	def __init__(self):
		super().__init__(scale=(.3,.5,.3),position=(9,-4,0),rotation_y=210)
		self.podium=Entity(scale=1,position=self.position)
		an.set_memory_glb_value(self,fps=22,sca=(.028/1.5,(.028-.01)/1.5,.028/1.5),model=f'res/pc/crash_idle.glb')
		an.set_glb_color(self,col=color.light_gray,UNLIT=False,brightness=1.5)
		PseudoPodium((self.x,self.y-.25,self.z))
	def update(self):
		self.new_index+=time.dt*self.fps
		if self.new_index >= len(self.frames):
			self.new_index=0
			return
		an.set_glb_frame(self)