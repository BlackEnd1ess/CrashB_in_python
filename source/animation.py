from panda3d.core import TransparencyAttrib
import status,_core,_loc,sound,time,random
from ursina.ursinastuff import destroy
from panda3d.core import NodePath
from ursina import Entity,color
import gltf

non_loop_index=(3,4,6,9,10,11,15,16,18,19)

cf='res/box/anim/'
nf='res/npc/'

ASC=.0028

st=status
sn=sound
cc=_core
LC=_loc

######################## box animation #########################
vcol={3:color.rgb32(180,110,0),11:color.red,12:color.green,15:color.gold,16:color.rgb32(180,0,180)}
class BoxBreakAnimation(Entity):
	def __init__(self,pos,ID):
		if ID != 6:
			col=color.orange if not (ID in vcol) else vcol[ID]
			scr=.0005
			mdl='res/box/box_break.glb' if ID not in (11,12) else 'res/box/box_break_explode.glb'
		else:
			col=color.light_gray
			scr=.0008
			mdl='res/box/box_break_checkpoint.glb'
		super().__init__(position=(pos[0],pos[1]-.16,pos[2]))
		set_memory_glb_value(self,fps=25,sca=scr,model=mdl)
		set_glb_color(self,col=col,UNLIT=True,brightness=1.5)
		del pos,ID,col
	def refr_anim(self):
		s=self
		s.new_index+=time.dt*s.fps
		if s.new_index >= len(s.frames):
			destroy(s)
			return
		set_glb_frame(s)
	def update(self):
		if st.gproc():
			return
		self.refr_anim()

class BoxHitAnimation(Entity):
	def __init__(self,c):
		if not c:
			super().__init__()
			destroy(s)
			del c
			return
		mdl='res/box/box_switch.glb' if c.vnum in (9,10) else 'res/box/box_protected.glb'
		col=color.green if c.vnum == 10 else color.light_gray
		super().__init__(position=(c.x,c.y-.16,c.z))
		set_memory_glb_value(self,fps=25,sca=.0008,model=mdl)
		set_glb_color(self,col=col,UNLIT=True,brightness=1.3,transparency=False)
		self.box_root=c
		del mdl,c
	def update(self):
		if st.gproc():
			return
		s=self
		if not s.box_root:
			destroy(s)
			return
		if s.box_root.visible:
			s.box_root.visible=False
		s.new_index+=time.dt*s.fps
		if s.new_index >= len(s.frames):
			s.box_root.visible=True
			if s.box_root.vnum == 14:
				s.box_root.p_snd=False
			destroy(s)
			return
		set_glb_frame(s)

class BoxBounceAnimation(Entity):
	def __init__(self,c):
		s=self
		mdl={3:'res/box/box_bounce_multi.glb',7:'res/box/box_bounce_wood.glb',8:'res/box/box_bounce_iron.glb'}
		if c.vnum not in mdl or not c:
			super().__init__()
			destroy(s)
			del s,c,mdl
			return
		super().__init__(position=(c.x,c.y-.16,c.z))
		set_memory_glb_value(s,fps=25,sca=.0008,model=mdl[c.vnum])
		set_glb_color(s,col=color.light_gray,UNLIT=True,brightness=1.3)
		s.box_root=c
		del c,s
	def update(self):
		if st.gproc():
			return
		s=self
		if not s.box_root:
			destroy(s)
			return
		if s.box_root.visible:
			s.box_root.visible=False
		s.new_index+=time.dt*s.fps
		if s.new_index >= len(s.frames):
			s.box_root.visible=True
			destroy(s)
			return
		set_glb_frame(s)

###################################################################
###################################################################

def c_animation(idx):
	g=LC.ACTOR
	if idx != g.anim_idx:
		c_switch_model(g,idx)
		g.anim_idx=idx
	g.new_index+=time.dt*g.fps
	if g.new_index >= len(g.frames):
		if not st.death_event:
			cc.c_anim_flag(g.anim_idx)
		if idx in non_loop_index:
			return
		g.new_index=0
	set_glb_frame(g)

def c_switch_model(g,idx):
	if g.anim_idx == idx:
		return
	if g.frames:
		g.frames[g.frame_index].hide()
	g.root.hide()
	g.anim_idx=idx
	g.root=g.models[idx]
	g.frames=g.frames_all[idx]
	set_glb_color(g,col=color.white,UNLIT=False if idx in (14,17) else True,brightness=1.5)
	g.new_index=0
	g.frame_index=0
	g.frames[0].show()
	g.root.show()

def refr_player_animation(c):
	if c.is_flip:
		c_animation(8)#flip
		return
	if c.is_attack:
		c_animation(5)#spin
		return
	if c.stun_time > 0:
		c_animation(12)#stun fly
		return
	if c.pushed:
		c_animation(13)#push back
		return
	if c.standup:
		c_animation(11)#stand up from b smash
		return
	if c.is_landing and c.landed and c.b_smash and not c.standup:
		c_animation(10)#belly smash land
		return
	if c.jumping:
		if c.air_time < .1 and c.walking and not (c.is_flip or c.falling):
			c.is_flip=True
			c.frm=0
			return
		c_animation(4)#jump up
		return
	if c.landed:
		if st.p_idle(c) or c.freezed:
			if c.is_slp:
				c_animation(3)#idle ice slippery
				return
			c_animation(0)#idle stand
			return
		if c.walking and not c.jumping:
			if c.is_slp:
				c_animation(2)#slippery walk
				return
			#c_animation(1)#walk normal
			c_animation(1)#walk normal
			return
		if c.is_landing and not c.jumping:
			c_animation(6)#normal landing
			return
		return
	if c.falling:
		if c.b_smash:
			c_animation(9)#b smash
			return
		c_animation(7)#fall

def refr_npc_animation(n):
	n.new_index+=time.dt*n.fps
	if n.new_index >= len(n.frames):
		n.new_index=0
		return
	set_glb_frame(n)

###################################################################
###################################################################
alpha_type_info={0:TransparencyAttrib.MAlpha,
				1:TransparencyAttrib.MBinary,
				2:TransparencyAttrib.MDual,
				3:TransparencyAttrib.MMultisample,
				4:TransparencyAttrib.MNone}
def set_glb_transparency(m,alpha_type,alpha_value=100):
	m.root.setTransparency(alpha_type_info[alpha_type])
	m.root.setAlphaScale(alpha_value)
	m.root.setDepthWrite(True,100)
	m.root.setDepthTest(True,100)

def set_glb_color(g,col,UNLIT,brightness=1,transparency=True,double_sided=False):
	if not transparency:
		g.setTransparency(TransparencyAttrib.MNone,100)
		g.root.setTransparency(TransparencyAttrib.MNone,100)
	if double_sided:
		m.root.setTwoSided(True,100)
	if not UNLIT:
		g.root.setLightOff(0)
		g.setLightOff(0)
	else:
		g.clearLight()
		g.root.clearLight()
	g.root.setColorScale(col.r*brightness,col.g*brightness,col.b*brightness,col.a)
	g.setColorScale(col.r*brightness,col.g*brightness,col.b*brightness,col.a)

def set_glb_frame(g):
	if int(g.new_index) == g.frame_index:
		return
	g.frames[int(g.frame_index)].hide()
	g.frames[int(g.new_index)].show()
	g.frame_index=int(g.new_index)

##new loader
def get_glb_model(path):
	if path not in LC.GLB_CACHE:
		LC.GLB_CACHE[path]=NodePath(gltf.load_model(path,gltf.GltfSettings(legacy_materials=True,no_srgb=True)))
	return LC.GLB_CACHE[path]

def set_memory_glb_value(g,fps,sca,model):
	if getattr(g,'root',None) is not None:
		g.root.removeNode()
	if isinstance(model,str):
		model=get_glb_model(model)
	if model.find('**/frame_*').isEmpty():
		g.root=g.attachNewNode('model_root')
		model.instanceTo(g.root)
	else:
		g.root=model.copyTo(g)
	g.root.setScale(sca)
	g.frames=list(g.root.findAllMatches('**/frame_*'))
	g.frames.sort(key=lambda node:node.getName())
	g.frame_index=0
	g.new_index=0
	g.fps=fps
	for frame in g.frames:
		frame.hide()
	if g.frames:
		g.frames[0].show()
	g.root.show()

def load_glb_mem_list(g,fps,sca,lst):
	if hasattr(g,'models'):
		for root in g.models.values():
			root.removeNode()
	g.models={}
	g.frames_all={}
	if not lst:
		return
	for n,src in lst.items():
		if isinstance(src,str):
			src=get_glb_model(src)
		root=src.copyTo(g)
		root.setScale(sca)
		root.hide()
		frames=list(root.findAllMatches('**/frame_*'))
		frames.sort(key=lambda node:node.getName())
		for frame in frames:
			frame.hide()
		if frames:
			frames[0].show()
		g.models[n]=root
		g.frames_all[n]=frames
	g.root=g.models[0]
	g.frames=g.frames_all[0]
	g.root.show()
	g.frame_index=0
	g.new_index=0
	g.fps=fps