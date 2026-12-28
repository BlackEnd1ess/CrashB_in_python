from ursina import Entity,BoxCollider,Vec3,SpotLight,color,distance,lerp,scene
import _core,status,sound,ui,_loc,random,time,crate,settings,animation,_debug_
from ursina.ursinastuff import destroy
from panda3d.core import NodePath
from effect import GemFirework
import gltf

GEM_MAIN_SCALE=.0012
i_path='res/item/'
b='box'

an=animation
st=status
cc=_core
sn=sound
LC=_loc
r=random

##place wumpa fruits
def spawn_wumpa(pos,cnt,c_prg=False):
	for wpo in range(cnt):
		vpu=pos
		if cnt > 1:
			vpu=pos+(r.uniform(-.1,.1),r.uniform(0,.1),r.uniform(-.1,.1))
		else:
			vpu=pos+(0,0,r.uniform(-.01,.01))
		WumpaFruit(p=vpu,c_prg=c_prg)
		st.wumpas_in_level+=1
	del pos,cnt,c_prg,vpu,wpo

class WumpaFruit(Entity):
	def __init__(self,p,c_prg):
		s=self
		super().__init__(model='quad',texture=LC.wmp_texture[0],name='wmpf',position=(p[0],p[1],p[2]),scale=.22)
		s.collider=BoxCollider(s,size=Vec3(1.25,1.25,1.25))
		s.collider.visible=settings.debg_hitbox
		s.max_frm=len(LC.wmp_texture)-1+.99
		s.follow=False
		s.c_purge=c_prg
		s.spawn_pos=p
		s.spd=18
		s.frm=0
		s.unlit=bool(st.level_index == 8 and p[1] < -10)
		del p,c_prg,s
	def wumpa_destroy(self):
		if not self.c_purge:
			st.WMP_RESET.append(self.spawn_pos)
		destroy(self)
	def collect(self):
		cc.wumpa_count(1)
		self.wumpa_destroy()
	def update(self):
		if st.gproc():
			return
		s=self
		fp=distance(s,LC.ACTOR)
		if s.follow:
			s.position=lerp(s.position,(LC.ACTOR.x,LC.ACTOR.y+.2,LC.ACTOR.z),time.dt*s.spd)
			return
		if fp < 5:
			ui.wmp_anim(s)
			if fp < .4:
				s.follow=True

class ExtraLive(Entity):
	def __init__(self,pos):##mem texture
		s=self
		super().__init__(model='quad',texture=LC.extra_life_texture,name='exlf',position=pos,scale=(.4,.3),collider=None,unlit=False)
		s.collider=BoxCollider(s,size=Vec3(1.25,1.25,1.25))
		s.collider.visible=settings.debg_hitbox
		s.collected=False
		del pos,s
	def collect(self):
		cc.give_extra_live()
		destroy(self)
	def update(self):
		s=self
		if st.death_event:
			destroy(s)
			return
		if not s.collected:
			if distance(s,LC.ACTOR) < .5:
				s.collected=True
				s.collect()

class GemStone(Entity):
	def __init__(self,pos,ID):
		s=self
		s.gemID=ID
		if ID == 5:
			mdl=f'{i_path}gemstone/2.glb'
			gem_sca=GEM_MAIN_SCALE
		elif ID == 4:
			mdl=f'{i_path}gemstone/1.glb'
			gem_sca=GEM_MAIN_SCALE
		else:
			mdl=f'{i_path}gemstone/0.glb'
			gem_sca=GEM_MAIN_SCALE
			if ID == 1:
				gem_sca=(GEM_MAIN_SCALE,GEM_MAIN_SCALE/1.75,GEM_MAIN_SCALE)
			elif ID == 3:
				gem_sca=(GEM_MAIN_SCALE,GEM_MAIN_SCALE*1.5,GEM_MAIN_SCALE)
		super().__init__(name='gem',scale=.5,position=pos,collider=b)
		an.set_memory_glb_value(s,fps=0,sca=gem_sca,model=mdl)
		s.collider.visible=settings.debg_hitbox
		s.gem_visual()
		LC.C_GEM=s if (ID > 0) else None
		s.check_block_position()
		del pos,ID,s,gem_sca
	def check_block_position(self):
		s=self
		for vk in tuple(scene.entities):
			if not vk or vk == s:
				continue
			if not isinstance(vk,GemStone):
				continue
			if distance(s,vk) < .2:
				vk.position=(s.x,s.y+.225,s.z)
		del vk
	def set_gem_color(self):
		s=self
		if s.gemID in LC.GEM_MESH_COLOR:
			an.set_glb_color(s,col=LC.GEM_MESH_COLOR[s.gemID],UNLIT=True,brightness=1.5,transparency=False)
			return
		an.set_glb_color(s,col=LC.mesh_normal_gem_color,UNLIT=True,brightness=1.5,transparency=False)
	def gem_visual(self):
		s=self
		s.set_gem_color()
	def purge(self):
		s=self
		s.collider=None
		LC.C_GEM=None
		destroy(s)
	def collect(self):
		if self.gemID == 0:
			st.level_cle_gem=True
		else:
			st.color_gem_id=self.gemID
			st.level_col_gem=True
		sn.ui_audio(ID=5)
		st.show_gems=5
		GemFirework(col=self.color,pos=self.position)
		self.purge()
	def refr_func(self):
		s=self
		s.rotation_y-=time.dt*60
	def update(self):
		if st.gproc():
			return
		s=self
		s.refr_func()
		if cc.gem_challange_fail(s.gemID) or st.relic_challange:
			s.purge()

class EnergyCrystal(Entity):
	def __init__(self,pos):
		s=self
		super().__init__(name='crys',scale=.5,position=pos)
		an.set_memory_glb_value(s,fps=0,sca=.001,model=f'{i_path}crystal/crystal.glb')
		an.set_glb_color(s,col=color.magenta,UNLIT=True,brightness=1.5,transparency=False)
		s.glow=Entity(model='quad',texture=f'{i_path}crystal/crystal_shine.png',scale=(.3,.6),position=s.position,color=color.magenta,unlit=False)
		s.collider=b
		s.collider.visible=settings.debg_hitbox
		del pos,s
	def collect(self):
		s=self
		st.level_crystal=True
		sn.ui_audio(ID=5)
		st.show_gems=5
		GemFirework(col=color.magenta,pos=s.position)
		destroy(s.glow)
		destroy(s)
	def update(self):
		if not st.gproc():
			s=self
			kr=distance(s,LC.ACTOR) < 12
			s.glow.visible=kr
			s.visible=kr
			s.rotation_y-=time.dt*70

class TimeTrialClock(Entity):
	def __init__(self,pos):
		super().__init__(position=pos,scale=.5,name='clock',collider=b)
		an.set_memory_glb_value(self,fps=0,sca=.001,model=f'{i_path}clock/clock.glb')
		an.set_glb_color(self,col=color.rgb32(240,230,0),UNLIT=bool(st.level_index != 8),brightness=1.5)
		self.collider.visible=settings.debg_hitbox
		self.rsp=90
	def transform_box(self,bp,l):
		st.BOX_RESET.append((bp.vnum,bp.spawn_pos,bp.poly,bp.mark,bp.c_ID))
		crate.spawn(ID=15,p=bp.position,l=l)
		destroy(bp)
	def check_boxes(self):
		s=self
		for v in tuple(scene.entities):
			if v:
				if cc.is_box(v):
					if v.vnum in (1,7):
						s.transform_box(v,1)
					elif v.vnum in (2,6):
						s.transform_box(v,2)
					elif v.vnum == 4:
						s.transform_box(v,3)
					elif v.vnum == 13 and v.c_ID != 0:
						destroy(v)
		del v
	def collect(self):
		self.check_boxes()
		ui.RelicTimer()
		if st.aku_hit > 0:
			st.aku_hit=0
			sn.pc_audio(ID=6,pit=.8)
		TimeRelic(LC.gem_pod_position)
		destroy(self)
	def update(self):
		if st.gproc():
			return
		self.rotation_y+=time.dt*self.rsp

class TimeRelic(Entity):
	def __init__(self,pos,rank=0):
		s=self
		super().__init__(position=pos,scale=.5,name='relic',collider=b)
		an.set_memory_glb_value(s,fps=0,sca=.0012,model=f'{i_path}relic/relic.glb')
		an.set_glb_transparency(s,alpha_type=3,alpha_value=50)
		s.rank=rank
		s.spd=60
		del s,rank
	def collect(self):
		st.RELIC_TRIAL_DONE=True
		st.relic_rank=self.rank
		sn.ui_audio(ID=5)
		GemFirework(col=self.color,pos=self.position)
		destroy(self)
	def refr_function(self):
		s=self
		if st.relic_challange:
			s.rank=cc.refresh_relic_rank(st.level_index)
		s.rotation_y+=time.dt*s.spd
		if s.color != LC.relic_color[s.rank]:
			s.color=LC.relic_color[s.rank]
			an.set_glb_color(s,col=LC.relic_color[s.rank],UNLIT=True,brightness=1.5)
	def update(self):
		if st.gproc():
			return
		if st.death_event:
			destroy(self)
			return
		self.refr_function()