from ursina import Entity,EditorCamera,scene,color,Text,application,camera,time,invoke,ModelDebug
import gc,os,ui,settings,psutil,_loc,status,sys,sound,tracemalloc,item,types,_core
from panda3d.core import TextureAttrib,GeomNode
from panda3d.core import TransparencyAttrib
from collections import defaultdict
from collections import Counter
from ursina import Texture
import random
cc=_core
CV=camera.ui
st=status
LC=_loc

known_sequences=set()
snap1=None
snap2=None

#pos info
def pos_info(c):
	sx=f"{c.x:.1f}"
	syc=f"{c.y+.16:.2f}"#crate
	syw=f"{c.y+.2:.2f}"#wumpa
	sym=f"{c.y:.2f}"#npc
	sz=f"{c.z:.1f}"
	#print(f"mt.crate_plane(ID={random.randint(1,2)},POS=({sx},{syc},{sz}),CNT=[2,2])")
	#print(f"c.spawn(ID=2,p=({sx},{syc},{sz}))")
	#print(f"mt.crate_row(ID=2,POS=({sx},{syc},{sz}),WAY=2,CNT=1)")
	#print(f"mt.wumpa_row(POS=({sx},{syw},{sz}),CNT=4,WAY=0)")
	print(f"mt.wumpa_plane(POS=({sx},{syw},{sz}),CNT=[3,3])")
	#print(f"dg.ToxicBarrel(pos=({sx},{sym},{sz}))")
	#print(f'n.spawn(ID={random.randint(4,6)},POS=({sx},{sym},{sz}),DRC=2,RNG=3)')

def check_frame_owners():
	from collections import defaultdict

	entities={entity.getKey(): entity for entity in scene.entities}

	groups=defaultdict(lambda: {
		'geoms': set(),
		'vertices': 0,
		'instances': 0
	})

	for node in scene.findAllMatches('**/+GeomNode'):
		parent=node.getParent()

		if not parent.getName().startswith('frame_'):
			continue

		owner=None
		current=node

		while not current.isEmpty():
			owner=entities.get(current.getKey())

			if owner is not None:
				break

			current=current.getParent()

		if owner is None:
			name=f'UNBEKANNT | {node.getParent().getName()}'
		else:
			name=f'{type(owner).__name__} | {owner.name}'

		group=groups[name]
		group['instances']+=1

		gn=node.node()

		for i in range(gn.getNumGeoms()):
			geom=gn.getGeom(i)
			key=int(geom.this)

			if key not in group['geoms']:
				group['geoms'].add(key)
				group['vertices']+=geom.getVertexData().getNumRows()

	print('\n--- FRAME OWNERS ---')
	print(f'{"CLASS / ENTITY":55} {"NODES":>6} {"GEOMS":>6} {"VERTICES":>10}')

	for name,data in sorted(
		groups.items(),
		key=lambda item: item[1]['vertices'],
		reverse=True
	):
		print(
			f'{name[:55]:55} '
			f'{data["instances"]:6} '
			f'{len(data["geoms"]):6} '
			f'{data["vertices"]:10}'
		)

def check_remaining_textures_all():
	gc.collect()
	textures=Counter(
		str(obj.path)
		for obj in gc.get_objects()
		if type(obj) is Texture and obj.path
	)
	print('\n--- REMAINING TEXTURES ---')
	for path,count in sorted(textures.items()):
		print(f'{count:3} | {path}')

def check_glb_texture_memory():
	results=[]
	all_textures={}
	for path,model in LC.GLB_CACHE.items():
		textures={}
		for tex in model.findAllTextures():
			textures[int(tex.this)]=tex
		if not textures:
			continue
		est=sum(tex.estimateTextureMemory() for tex in textures.values())
		ram=sum(tex.getRamImageSize() for tex in textures.values())
		all_textures.update(textures)
		results.append((ram,est,path,textures))
	print('\n========== GLB TEXTURE MEMORY ==========')
	for ram,est,path,textures in sorted(results,key=lambda r:r[0],reverse=True):
		print(
			f'\nRAM: {ram/1024**2:7.2f} MB | '
			f'EST: {est/1024**2:7.2f} MB | '
			f'{path}')
		for tex in textures.values():
			print(f'    {tex.getXSize()}x{tex.getYSize()} | '
				f'RAM: {tex.getRamImageSize()/1024**2:.2f} MB | '
				f'NAME: {tex.getName()}')
	total_ram=sum(tex.getRamImageSize() for tex in all_textures.values())
	total_est=sum(tex.estimateTextureMemory() for tex in all_textures.values())
	print('\n========== SUMMARY ==========')
	print(f'CACHED MODELS: {len(LC.GLB_CACHE)}')
	print(f'UNIQUE TEXTURES: {len(all_textures)}')
	print(f'TOTAL RAM: {total_ram/1024**2:.2f} MB')
	print(f'TOTAL EST: {total_est/1024**2:.2f} MB')

def check_remaining_textures():
	gc.collect()
	counts=Counter(obj.name for obj in gc.get_objects() if type(obj).__module__ == 'ursina.texture' and type(obj).__name__ == 'Texture')
	print('\n--- TEXTURES AFTER CLEANUP ---')
	for name in ('block.png',
			'broken_wall.png',
			'ruins_scn.png',
			'fire_trap.png',
			'bush.png',
			'tile.png',
			'swr_tile.png',
			'lab_ptf.png',
			'lab_ptf_e.png',
			'w0.png'):
		print(name, counts[name])

def show_all_lists():
	for mod_name in ('_loc','status','danger','objects','npc'):
		mod=sys.modules.get(mod_name)
		if not mod:
			continue
		for name,obj in vars(mod).items():
			if isinstance(obj,(list,dict,set,tuple)):
				print(f'{mod_name}.{name}: {type(obj).__name__} | {len(obj)} Einträge')

def show_box_pos():
	for ab in tuple(scene.entities):
		if cc.is_box(ab):
			ab.alway_on_top=True
			ptint(ab.position)

#collect all gems in level and finish them
def complete_level():
	print(f'COMPLETE ALL GEMS IN LEVEL: {st.level_index}')
	st.RELIC_TRIAL_DONE=True
	st.relic_rank=0
	st.RELIC.append((st.level_index,st.relic_rank))
	st.level_cle_gem=True
	for collect_all in scene.entities[:]:
		if not collect_all:
			continue
		if collect_all.name in LC.item_lst:
			if not collect_all.name in ('wmpf','clock','exlf'):
				collect_all.collect()
	st.show_gems=5
	sound.ui_audio(ID=4)
	#invoke(lambda:setattr(LC.ACTOR,'position',LC.lv_fin_pos),delay=1)

def editor_modus():
	LC.ACTOR.freezed=True
	EditorCamera()

#check multible objects where in memory
def chck_mem():
	TRG='Entity'
	ATR='name'
	all_objects=gc.get_objects(generation=2)
	class_counts=Counter()
	details=[]
	os.system('cls')
	for obj in all_objects:
		if isinstance(obj,(Entity)):
			class_name=type(obj).__name__
			class_counts[class_name]+=1
			if class_name == TRG and obj.parent == scene:
				fs=getattr(obj,ATR)
				details.append(fs)
	print("MEMORY INFO:")
	print(' ')
	for class_name, count in class_counts.items():
		print(f"{class_name}: {count} Instances")
	print("\n",TRG,'-results in MEMORY:')
	for i, filename in enumerate(details,1):
		print(f"{TRG} {i}: {ATR} = {filename if filename else 'NONE'}")

def debug_render_depth(e):
	print('NAME:',e.name)
	print('PARENT:',e.getParent())
	print('BIN:',e.getBinName(),e.getBinDrawOrder())
	print('DEPTH TEST:',e.getDepthTest())
	print('DEPTH WRITE:',e.getDepthWrite())
	print('POS:',e.getPos())
	print('---')

prev_sizes={}
def make_snap():
	global prev_sizes
	current_sizes = {}
	for obj in gc.get_objects():
		if isinstance(obj, list) or isinstance(obj, set):
			obj_id = id(obj)
			obj_len = len(obj)
			current_sizes[obj_id] = (obj, obj_len)
			if obj_id in prev_sizes:
				old_len = prev_sizes[obj_id][1]
				if obj_len != old_len and obj_len > 0:
					print(f"{type(obj)} hat sich geändert: {old_len} -> {obj_len} Elemente -> {repr(obj)[:100]}")
		else:
			if obj_len > 0:
				print(f"Neue {type(obj)} entdeckt: {obj_len} Elemente -> {repr(obj)[:100]}")
	## Snapshot für den nächsten Vergleich speichern
	prev_sizes=current_sizes
	##snapshots
	if st.SNAP_NUM <= 0:
		tracemalloc.start(25)
		st.snap1=tracemalloc.take_snapshot()
		st.SNAP_NUM+=1
		return
	if st.SNAP_NUM == 1:
		st.SNAP_NUM=5
		st.snap2=tracemalloc.take_snapshot()
		top_stats = st.snap2.compare_to(st.snap1,'lineno')
		print("\nTop Speicherzuwachs nach Zeile:\n")
		for stat in top_stats[:30]:
			print(stat)

def dev_console():
	print("-"*20)
	print('Crash Bandicoot DEV CONSOLE')
	exec('import crate,item,npc', globals())
	exec('c=crate', globals())
	exec('n=npc', globals())
	cmd = input(">>> ")
	if cmd.strip() in {"exit", "quit"}:
		return
	try:
		exec(cmd, globals())
	except Exception as e:
		print("Error:", e)

def show_instance_count():
	os.system('cls')
	print("Entities:", len(scene.entities))
	print("Sequences:", len(application.sequences))
	print("GC objects:", len(gc.get_objects()))
	print("----")

def show_growth():
	for obj in gc.get_objects():
		if isinstance(obj, dict):
			size = sys.getsizeof(obj)
			if size > 5000:  # nur große
				print("DICT:", size, obj.keys())

def show_sequences():
	print('before remove',len(application.sequences))
	for seq in application.sequences:
		if seq.finished:
			print(seq.funcs)
	print('after remove: ',len(application.sequences))

class COUNT_ENGINE_READ_FILE(Entity):
	def __init__(self,typ=0):
		super().__init__(eternal=True,parent=camera.ui)
		self.info_0=Text('',scale=2,position=(.2,.2,0),color=color.cyan)
		self.info_1=Text('',scale=2,position=(.2,.1,0),color=color.cyan)
		self.info_2=Text('',scale=2,position=(.2,0,0),color=color.cyan)
		self.info_3=Text('',scale=2,position=(.2,-.1,0),color=color.cyan)
		self.info_4=Text('',scale=2,position=(.2,-.2,0),color=color.cyan)
		self.typ=typ
		self.tme=0
#	def refr_texture_dbg(self):
#		self.info_0.text=f'calls ::{TextureDebug.calls}'
#		self.info_1.text=f'cache ::{TextureDebug.cache_hits}'
#		self.info_2.text=f'disk ::{TextureDebug.disk_searches}'
#		self.info_3.text=f'created ::{TextureDebug.created}'
#		self.info_4.text=f'misses ::{TextureDebug.misses}'
	def refr_model_dbg(self):
		self.info_0.text=f'calls ::{ModelDebug.calls}'
		self.info_1.text=f'cache ::{ModelDebug.cache_hits}'
		self.info_2.text=f'disk ::{ModelDebug.disk_searches}'
		self.info_3.text=f'created ::{ModelDebug.created}'
		self.info_4.text=f'misses ::{ModelDebug.misses}'
	def update(self):
		s=self
		s.tme+=time.dt
		if s.tme > .5:
			s.tme=0
			s.refr_model_dbg()

def show_level_mem():
	acv=psutil.Process(os.getpid())
	print(acv.memory_info().rss/(1024*1024))

def mem_info(tag=''):
	p=psutil.Process(os.getpid())
	print(f'RAM [{tag}]: {p.memory_info().rss/1024/1024:.1f} MB')

#player attr info
class PlayerDBG(Entity):
	def __init__(self):
		sx=-.87
		fw=1.5
		hg=.225
		s=self
		super().__init__()
		tct=settings.debg_color
		Entity(model='quad',position=(-.76,-.1),color=color.black,alpha=.75,scale=(.4,1),z=1,parent=CV)
		s.is_pause=Text(color=tct,font=ui._fnt,position=(sx,hg+.160),parent=CV,scale=fw)
		s.debg_xry=Text(color=tct,font=ui._fnt,position=(sx,hg+.135),parent=CV,scale=fw)
		s.debg_htb=Text(color=tct,font=ui._fnt,position=(sx,hg+.110),parent=CV,scale=fw)
		s.debg_gdm=Text(color=tct,font=ui._fnt,position=(sx,hg+.085),parent=CV,scale=fw)
		s.relic_time=Text(color=tct,font=ui._fnt,position=(sx,hg+.05),parent=CV,scale=fw)
		s.sq_active=Text(color=tct,font=ui._fnt,position=(sx,hg+.025),parent=CV,scale=fw)
		s.fwt_state=Text(color=tct,font=ui._fnt,position=(sx,hg),parent=CV,scale=fw)
		s.frz_state=Text(color=tct,font=ui._fnt,position=(sx,hg-.025),parent=CV,scale=fw)
		s.sta_state=Text(color=tct,font=ui._fnt,position=(sx,hg-.05),parent=CV,scale=fw)
		s.gnd_state=Text(color=tct,font=ui._fnt,position=(sx,hg-.075),parent=CV,scale=fw)
		s.frl_state=Text(color=tct,font=ui._fnt,position=(sx,hg-.1),parent=CV,scale=fw)
		s.atk_state=Text(color=tct,font=ui._fnt,position=(sx,hg-.125),parent=CV,scale=fw)
		s.bly_state=Text(color=tct,font=ui._fnt,position=(sx,hg-.15),parent=CV,scale=fw)
		s.flp_state=Text(color=tct,font=ui._fnt,position=(sx,hg-.175),parent=CV,scale=fw)
		s.jmp_state=Text(color=tct,font=ui._fnt,position=(sx,hg-.2),parent=CV,scale=fw)
		s.lnd_state=Text(color=tct,font=ui._fnt,position=(sx,hg-.225),parent=CV,scale=fw)
		s.fal_state=Text(color=tct,font=ui._fnt,position=(sx,hg-.25),parent=CV,scale=fw)
		s.run_state=Text(color=tct,font=ui._fnt,position=(sx,hg-.275),parent=CV,scale=fw)
		s.idl_state=Text(color=tct,font=ui._fnt,position=(sx,hg-.3),parent=CV,scale=fw)
		s.bns_state=Text(color=tct,font=ui._fnt,position=(sx,hg-.325),parent=CV,scale=fw)
		s.skl_state=Text(color=tct,font=ui._fnt,position=(sx,hg-.35),parent=CV,scale=fw)
		s.gem_state=Text(color=tct,font=ui._fnt,position=(sx,hg-.375),parent=CV,scale=fw)
		s.slp_state=Text(color=tct,font=ui._fnt,position=(sx,hg-.4),parent=CV,scale=fw)
		s.inw_state=Text(color=tct,font=ui._fnt,position=(sx,hg-.425),parent=CV,scale=fw)
		s.ind_state=Text(color=tct,font=ui._fnt,position=(sx,hg-.45),parent=CV,scale=fw)
		s.inj_state=Text(color=tct,font=ui._fnt,position=(sx,hg-.475),parent=CV,scale=fw)
		s.aku_state=Text(color=tct,font=ui._fnt,position=(sx,hg-.5),parent=CV,scale=fw)
		s.mem_state=Text(color=tct,font=ui._fnt,position=(sx,hg-.55),parent=CV,scale=fw)
		s.ent_state=Text(color=tct,font=ui._fnt,position=(sx,hg-.575),parent=CV,scale=fw)
		s.fps_state=Text(color=tct,font=ui._fnt,position=(sx,hg-.6),parent=CV,scale=fw)
		s.dscr_text=Text('player pos:',color=color.azure,font=ui._fnt,position=(sx+.05,hg-.64),parent=CV,scale=1.3)
		s.ppo_state=Text(color=tct,font=ui._fnt,position=(sx,hg-.665),parent=CV,scale=fw)
		s.process=psutil.Process(os.getpid())
		s.cpu_usage=s.process.cpu_percent()
		s.tme=3
	def count_entities(self):
		c=0
		q={g for g in scene.entities if (g.enabled)}
		for k in q:
			c+=1
		return c
	def update(self):
		s=self
		if s.tme > 0:
			s.tme-=time.dt
			return
		s.tme=.5
		rv=LC.ACTOR
		mem_usage=s.process.memory_info().rss/(1024*1024)
		s.ent_state.text=f'INSTANCES   : {s.count_entities()}/{len(scene.entities)}'
		s.fps_state.text=f'GRAPH FPS   : {int(1//time.dt_unscaled)}'
		s.mem_state.text=f'MEMORY USAGE: {mem_usage:.0f} MB'
		s.ppo_state.text=f'x{rv.x:.1f}  y{rv.y:.2f}  z{rv.z:.1f}'
		s.aku_state.text=f'AKU-AKU HIT : {st.aku_hit}'
		s.ind_state.text=f'INDOOR ZONE : {(rv.indoor > 0)}'
		s.inw_state.text=f'WATER ZONE  : {bool(rv.in_water)}'
		s.slp_state.text=f'IS SLIPPERY : {rv.is_slp > 0}'
		s.bns_state.text=f'BONUS ROUND : {st.bonus_round}'
		s.gem_state.text=f'GEM ROUTE   : {st.death_route}'
		s.skl_state.text=f'SKULL ROUTE : {st.skull_route}'
		s.idl_state.text=f'IDLE STATUS : {st.p_idle(LC.ACTOR)}'
		s.run_state.text=f'WALK STATUS : {rv.walking}'
		s.fal_state.text=f'FALL STATUS : {rv.falling}'
		s.lnd_state.text=f'LAND STATUS : {rv.is_landing}'
		s.jmp_state.text=f'JUMP STATUS : {rv.jumping}'
		s.flp_state.text=f'FLIP STATUS : {rv.is_flip}'
		s.bly_state.text=f'BELLY SMASH : {rv.b_smash}'
		s.atk_state.text=f'IS ATTACK   : {rv.is_attack}'
		s.frl_state.text=f'FIRST LAND  : {rv.frst_lnd}'
		s.gnd_state.text=f'IS LANDED   : {rv.landed}'
		s.sta_state.text=f'STAND UP    : {rv.standup}'
		s.inj_state.text=f'INJURED     : {rv.injured}'
		s.frz_state.text=f'FREEZED     : {rv.freezed}'
		s.fwt_state.text=f'FALL TIME   : {rv.fall_time:.1f}'
		s.sq_active.text=f'ACTIVE SEQs : {len(application.sequences)}'
		s.relic_time.text=f'RELIC STOP : {st.relic_time_stop}'
		s.debg_htb.text=f'SHOW HITBOX : {settings.debg_hitbox}'
		s.debg_gdm.text=f'IS GOD MODE : {settings.debg_gm}'
		s.debg_xry.text=f'XRAY OBJECT : {settings.debg_xray}'
		s.is_pause.text=f'GAME PAUSE  : {st.pause}'

#mem check
class MemoryGrowTracker(Entity):
	def __init__(self,interval=5,threshold=100000,**kwargs):
		super().__init__(**kwargs)
		self.interval = interval
		self.threshold = threshold
		self.previous_snapshot = {}
		invoke(self.track_memory_growth,delay=self.interval)
	def get_memory_snapshot(self):
		snapshot = defaultdict(int)
		for obj in gc.get_objects():
			try:
				class_name = type(obj).__name__
				snapshot[class_name] += sys.getsizeof(obj)
			except Exception:
				pass
		return snapshot
	def track_memory_growth(self):
		current_snapshot = self.get_memory_snapshot()
		growth = {}
		for class_name, current_size in current_snapshot.items():
			previous_size = self.previous_snapshot.get(class_name, 0)
			size_increase = current_size - previous_size
			if size_increase > self.threshold:
				growth[class_name] = size_increase
		self.previous_snapshot = current_snapshot
		if growth:
			print("\nKlassen mit signifikantem Speicherwachstum:")
			for class_name, increase in growth.items():
				print(f"{class_name}: +{increase / 1024:.2f} KB")
		invoke(self.track_memory_growth, delay=self.interval)
		print('#'*20)