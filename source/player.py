from ursina import Entity,BoxCollider,invoke,Vec3,color,time,raycast,held_keys,math,EditorCamera,Circle
import _core,status,animation,sound,_loc,settings,_debug_
from effect import WarpRingEffect
from math import atan2

debg=_debug_
an=animation
sg=settings
st=status
sn=sound
cc=_core
LC=_loc

fpl='res/pc/'
crash_animation={0:f'{fpl}crash_idle.glb',
				1:f'{fpl}crash_run.glb',
				2:f'{fpl}crash_ice_start.glb',
				3:f'{fpl}crash_ice_stop.glb',
				4:f'{fpl}crash_jump_up.glb',
				5:f'{fpl}crash_spin.glb',
				6:f'{fpl}crash_land.glb',
				7:f'{fpl}crash_fall.glb',
				8:f'{fpl}crash_flip.glb',
				9:f'{fpl}crash_belly_smash.glb',
				10:f'{fpl}crash_belly_land.glb',
				11:f'{fpl}crash_standup.glb',
				12:f'{fpl}crash_stun_fly.glb',
				13:f'{fpl}crash_push_back.glb',
				#death animation
				14:f'{fpl}crash_death_angel.glb',
				15:f'{fpl}crash_death_water.glb',
				16:f'{fpl}crash_death_fire.glb',
				17:f'{fpl}crash_death_electric.glb',
				18:f'{fpl}crash_death_sting.glb',
				19:f'{fpl}crash_death_buried.glb'}

class pShadow(Entity):## shadow point
	def __init__(self):
		s=self
		super().__init__(model=Circle(32,thickness=.25,radius=.1),rotation_x=90,color=color.black)
		LC.IGNORE.append(s)
		s.box_cover_y=.165
		_loc.shdw=s
		del s
	def refr_function(self):
		s=self
		s.x=LC.ACTOR.x
		s.z=LC.ACTOR.z
		krf=raycast(LC.ACTOR.world_position,Vec3(0,-1,0),distance=3,ignore=LC.IGNORE,debug=False)
		if krf:
			if not s.visible:
				s.visible=True
			kx=krf.entity
			if not kx.name in LC.item_lst|LC.trigger_lst:
				if cc.is_box(kx):
					if s.y != kx.y+s.box_cover_y:
						s.y=kx.y+s.box_cover_y
					return
				if not LC.ACTOR.landed:
					s.y=krf.world_point.y+.01
					return
				if LC.ACTOR.air_time <= 0:
					s.y=LC.ACTOR.y+.01
		else:
			if s.visible:
				s.visible=False
	def update(self):
		if st.gproc():
			return
		self.refr_function()

class CrashB(Entity):##player
	def __init__(self,pos):
		s=self
		super().__init__(scale=(.3,.5,.3),position=pos,collider='box',unlit=False)
		s.collider=BoxCollider(s,center=Vec3(0,.625,0))
		cc.set_val(s)
		an.load_glb_mem_list(s,fps=20,sca=(.0028,.0028-.001,.0028),lst=crash_animation)
		WarpRingEffect()
		pShadow()
		s.KEY_ACT={sg.MNU_KEY:lambda:cc.game_pause(),sg.JMP_KEY:lambda:s.check_jump(),sg.IFC_KEY:lambda:cc.show_status_ui(),sg.ATK_KEY:lambda:s.spin_attack(),sg.BLY_KEY:lambda:s.belly_smash(),sg.FWD_KEY:lambda:setattr(s,'CMS',2.9),sg.BCK_KEY:lambda:setattr(s,'CMS',3.6)}
		if sg.debg:
			debg.PlayerDBG()
			s.dev_act={sg.DEV_WARP:lambda:setattr(s,'position',(200,3,-3)),
						sg.DEV_INFO:lambda:_debug_.complete_level(),
						sg.DEV_COLL:_debug_.check_glb_texture_memory,
						#sg.DEV_INFO:lambda:_debug_.pos_info(s),
						sg.DEV_ECAM:lambda:_debug_.editor_modus(),
						sg.DEV_TERM:lambda:_debug_.dev_console()}
		LC.IGNORE.append(s)
		del pos
	def input(self,key):
		s=self
		if not st.p_rst(s):
			if key in s.KEY_ACT:
				s.KEY_ACT[key]()
			if sg.debg:
				if key in s.dev_act:
					s.dev_act[key]()
		del key
	def belly_smash(self):
		s=self
		if s.jumping or not s.landed:
			if not s.b_smash:
				s.b_smash=True
				s.landing=False
				s.jumping=False
				s.is_flip=False
				s.animate_y(s.y+.45,.2)
	def spin_attack(self):
		s=self
		if not s.is_attack and s.atk_cooldown <= 0:
			s.is_attack=True
			s.atk_cooldown=.35
			s.atk_duration=.25
			s.is_flip=False
			s.is_landing=False
			s.standup=False
			sn.pc_audio(ID=3)
			return
		sn.pc_audio(ID=4)
	def move(self):
		s=self
		mvx=held_keys[sg.RGT_KEY]-held_keys[sg.LFT_KEY]
		mvz=held_keys[sg.FWD_KEY]-held_keys[sg.BCK_KEY]
		if mvx != 0 or mvz != 0:
			length=math.sqrt(mvx*mvx+mvz*mvz)
			mvx/=length
			mvz/=length
			mvD=Vec3(mvx,0,mvz)
		else:
			mvD=Vec3(0,0,0)
		s.direc=mvD
		cc.wall_hit_idle(s)
		if s.is_slp:
			cc.c_slide(s)
		if mvD.x != 0 or mvD.z != 0:
			cc.wall_hit_walk(s)
			return
		s.wksn=0
		s.walking=False
	def walk_event(self):
		s=self
		s.walking=True
		if not s.landed:
			return
		if s.is_landing:
			s.is_landing=False
		s.wksn=max(s.wksn-time.dt,0)
		if s.wksn <= 0:
			s.wksn=.5 if s.is_slp else .35
			if not s.jumping:
				sn.footstep(s)
	def jump_typ(self,typ):
		s=self
		s.vpos=s.y+s.jmp_hgt[typ]
		s.jmp_typ=typ
		s.fall_time=0
		s.frst_lnd=True
		s.jumping=True
		if typ == 3:
			s.b_smash=False
	def jump(self):
		s=self
		if held_keys[settings.JMP_KEY]:
			s.space_time+=time.dt
			if s.space_time > .2:
				s.vpos+=.25*time.dt
		s.y=lerp(s.y,s.vpos,time.dt*s.jmp_pwr[s.jmp_typ])
		if abs(s.y-s.vpos) < .1:
			s.space_time=0
			s.jumping=False
	def check_jump(self):
		s=self
		if s.landed and not (s.jumping or s.falling):
			s.landed=False
			sn.pc_audio(ID=1)
			s.jump_typ(0)
	def anim_land(self):
		s=self
		s.is_flip=False
		s.is_landing=True
		s.jmp_typ=0
	def death_action(self):
		s=self
		if s.rotation_y != 180:
			s.rotation_y=180
		if not s.dth_cause in (1,5,9):
			if not s.dth_block:
				s.dth_block=True
				dsn={2:lambda:sn.pc_audio(ID=15,pit=.35),3:lambda:sn.pc_audio(ID=10,pit=.75),4:lambda:sn.pc_audio(ID=19,pit=1.2),6:lambda:sn.pc_audio(ID=20)}
				if s.dth_cause in dsn:
					dsn[s.dth_cause]()
			if s.dth_cause == 8:
				s.y=s.burr_y
			#		14:angel, 15:water, 16:fire, 17:electric, 18: stung, 19: buried
			an.c_animation({2:14,3:15,4:16,6:17,7:18,8:19}[s.dth_cause])
		if s.dth_cause == 5:
			s.visible=False
		if s.dth_cause == 2:
			s.y+=time.dt/2
		if s.dth_cause == 1:
			s.y-=time.dt*3
		s.dth_reset+=time.dt
		if s.dth_reset > 5:
			s.dth_reset=0
			cc.reset_state(s)
	def hurt_visual(self):
		for vkh in range(7):
			invoke(lambda:cc.hurt_blink(self),delay=vkh/3)
		del vkh
	def c_physic(self):
		s=self
		cc.various_val(s)
		cc.check_ceiling(s)
		if not s.jumping:
			cc.check_floor(s)
	def c_interact(self):
		s=self
		s.move()
		if not st.death_event:
			s.c_camera()
		if s.jumping:
			s.jump()
		if s.b_smash:
			cc.c_smash(s)
		if s.is_attack:
			cc.c_spin(s)
		if st.aku_hit >= 3:
			cc.c_shield()
	def c_camera(self):
		s=self
		if st.bonus_round:
			cc.cam_bonus(s)
			return
		if s.indoor > 0:
			cc.cam_indoor(s)
			return
		cc.cam_level(s)
	def update(self):
		if st.gproc():
			return
		s=self
		if st.death_event:
			s.death_action()
			return
		s.c_physic()
		if not st.p_rst(s):
			s.c_interact()
		an.refr_player_animation(s)