from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[2]
D=P/'Blender/Scripts'
lines=(D/'base.obj').read_text().splitlines()
V=np.array([list(map(float,l.split()[1:4])) for l in lines if l.startswith('v ')])
for name in ['check','m2','m3']:
 a=np.loadtxt(D/(name+'.target'))
 V[a[:,0].astype(int)]+=a[:,1:]/3
F=[]; U=[]; J={}; UV=[]
for l in lines:
 if l.startswith('vt '):UV.append(tuple(map(float,l.split()[1:3])))
 if l.startswith('g '):g=l.split()[1]
 if l.startswith('f '):
  ids=[int(w.split('/')[0])-1 for w in l.split()[1:]]
  if g=='body':
   F.append(ids);U.extend([UV[int(w.split('/')[1])-1] for w in l.split()[1:]])
  if g.startswith('joint-'):J.setdefault(g[6:],set()).update(ids)
V=V[:,[0,2,1]];V[:,1]*=-1
V[:,2]-=V[:13380,2].min()
V*=16.2/V[:13380,2].max()
J={k:V[list(v)].mean(0) for k,v in J.items()}

import bpy as b, mathutils as mu
from math import *
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.unit_settings.system='METRIC'
def mat(name,c,rough=.58,scale=0):
 m=b.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c,1)
 t=m.node_tree;bs=t.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=rough
 if scale:
  n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale
  bump=t.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.00035
  t.links.new(n.outputs[0],bump.inputs['Height']);t.links.new(bump.outputs[0],bs.inputs['Normal'])
 return m
skin=mat('Clay | complexion unknown',(.48,.35,.276),.52,640)
bs=skin.node_tree.nodes.get('Principled BSDF');bs.inputs['Subsurface Weight'].default_value=.08;bs.inputs['Subsurface Scale'].default_value=.0018
lip=mat('Lip',(.35,.187,.142));hair=mat('Hair',(.029,.019,.015),.47,85);ridge=mat('Wave',(.048,.032,.022),.44)
ink=mat('Lash',(.009,.006,.005));iris=mat('Iris',(.076,.044,.026),.29);white=mat('Sclera',(.7,.63,.54),.23)
iv=mat('Jacket',(.69,.632,.536),.78,420);dark=mat('Crepe',(.045,.039,.036),.8,380);trim=mat('Fold',(.52,.468,.39),.72,300);pin=mat('Ornament',(.8,.76,.65),.28)
objs=[]
def mesh(n,v,f,m,sub=1):
 d=b.data.meshes.new(n);d.from_pydata(np.array(v)*.1,[],f);d.update()
 o=b.data.objects.new(n,d);s.collection.objects.link(o);objs.append(o);d.materials.append(m)
 for p in d.polygons:p.use_smooth=True
 if sub:
  mod=o.modifiers.new('Finish','SUBSURF');mod.levels=sub;mod.render_levels=sub
 return o
def loft(n,rows,m,N=48,sub=2,full=True):
 v=[r(i*2*pi/(N if full else N-1)) for r in rows for i in range(N)]
 f=[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(len(rows)-1) for i in range(N if full else N-1)]
 return mesh(n,v,f,m,sub)
def egg(n,loc,r,m,tilt=0):
 def row(t):
  def at(a):
   x,y,z=r[0]*cos(t)*sin(a),-r[1]*cos(t)*cos(a),r[2]*sin(t)
   return np.array(loc)+[x*cos(tilt)-z*sin(tilt),y,z*cos(tilt)+x*sin(tilt)]
  return at
 return loft(n,[row(t) for t in np.linspace(-pi/2,pi/2,17)],m,32,1)
def line(n,pts,rad,m):
 rows=[]
 for i,p in enumerate(pts):
  t=np.array(pts[min(i+1,len(pts)-1)])-pts[max(0,i-1)]
  t=t/np.linalg.norm(t);u=np.cross(t,[0,1,0]);u/=np.linalg.norm(u);w=np.cross(t,u)
  rows.append(lambda a,p=p,u=u,w=w,i=i:p+rad[i]*(u*cos(a)+w*sin(a)))
 return loft(n,rows,m,8,2)
x,y,z=V.T
def fall(a,c,h):return np.exp(-((a-c)/h)**2)
# Reference A: fuller lower cheek, compact lower face, nose projection and soft smile
face=fall(y,-1.26,.54)
x*=1+face*(.112*fall(z,14.57,.35)+.038*fall(z,15,.35))
y-=face*(.083*fall(x,0,.134)*fall(z,14.88,.26)+.06*fall(abs(x),.39,.21)*fall(z,14.85,.17)+.034*fall(x,0,.2)*fall(z,14.24,.1))
z+=face*(.045*fall(abs(x),.229,.09)*fall(z,14.51,.102)+.037*fall(z,14.16,.2)+.012*x*fall(z,15.27,.11))
body=mesh('Messaadi | estimated anatomy',V[:max(map(max,F))+1],F,skin,2)
uv=body.data.uv_layers.new()
uv.data.foreach_set('uv',np.array(U,dtype='f').ravel())
body.data.materials.append(lip)
for p in body.data.polygons:
 X,Y,Z=p.center*10
 if Y< -1.362 and (X/.254)**2+((Z-14.499)/.064)**2<1:p.material_index=1
for p in body.data.polygons:p.material_index=0
color=body.data.color_attributes.new(name='Tones',type='FLOAT_COLOR',domain='POINT')
for i,(u,v,h) in enumerate(V[:len(color.data)]):
 t=exp(-((h-14.503-.035*fall(abs(u),.23,.08))/.073)**4-(u/.217)**6)*fall(v,-1.442,.102)
 shadow=.22*fall(abs(u),.34,.165)*fall(h,15.161,.113)*fall(v,-1.29,.135)
 color.data[i].color=(*(np.array([.48,.35,.276])*(1-shadow)-t*np.array([.153,.212,.16])),1)
attr=skin.node_tree.nodes.new('ShaderNodeVertexColor');attr.layer_name='Tones'
skin.node_tree.links.new(attr.outputs[0],bs.inputs['Base Color'])
for a in [-1,1]:
 X=a*.299
 egg('Eye',(X,-1.146,15.13),(.133,.133,.133),white)
 egg('Iris',(X,-1.274,15.132),(.057,.009,.057),iris)
 egg('Pupil',(X,-1.283,15.132),(.025,.005,.025),ink)
 egg('Catchlight',(X-.017,-1.287,15.154),(.009,.003,.009),white)
 line('Lid',[(a*u,v,h) for u,v,h in [(.17,-1.303,15.12),(.24,-1.304,15.179),(.31,-1.293,15.19),(.403,-1.251,15.169),(.455,-1.205,15.138)]],[.001,.006,.009,.009,.001],hair)
 line('Brow',[(a*u,v,h) for u,v,h in [(.117,-1.395,15.28),(.208,-1.4,15.312),(.34,-1.36,15.35),(.46,-1.279,15.35),(.56,-1.17,15.287)]],[.009,.031,.032,.024,.002],hair)
# sweeping hairline with raised rear volume
def cap(t):
 def at(a):
  h=15.13+.61*cos(a)+.09*sin(2*a)-.15*exp(-((abs(sin(a))-.9)/.14)**2)
  f=t*pi*.5
  R=cos(f)*(1+.035*sin(11*a+5*t)+.012*sin(33*a+12*t))
  return [.842*R*sin(a)-.12*t,-.395-1.098*R*cos(a)+.18*t,h+(16.385-h)*sin(f)+.06*sin(3*a)*sin(pi*t)]
 return at
loft('Swept crown',[cap(t) for t in np.linspace(0,1,25)],hair,112)
for j in range(52):
 line('Comb ridge',[cap(t)(j*pi/26+.45*t) for t in np.linspace(.015,.91,16)],[.001]+[.007]*14+[.001],ridge if j%4==0 else hair)
egg('Gathered hair',(-.09,.36,15.55),(.818,.615,.695),hair)
for j in range(3):
 line('Marcel wave',[(-.78,-.56,15.49+j*.08),(-.59,-1.14,15.74+j*.096),(-.26,-1.46,15.89+j*.105),(.12,-1.49,15.77+j*.11),(.5,-1.28,15.69+j*.102),(.76,-.84,15.38+j*.112)],[.01,.089,.108,.087,.102,.006],hair)
def cloth(n,levels,m,open=False):
 def row(h,w,d,c,g):
  def at(t):
   t=g+t*(1-g/pi)
   r=1+(.018 if h<9 else .009)*cos(16*t+.4*h)
   return [w*r*sin(t),c-d*r*cos(t),h]
  return at
 o=loft(n,[row(*r) for r in levels],m,80,2,not open)
 mod=o.modifiers.new('Hem','SOLIDIFY');mod.thickness=.002
 return o
cloth('Skirt | conjecture',[(3.4,2.37,1.54,-.34,0),(3.45,2.37,1.54,-.34,0),(6,2.2,1.55,-.32,0),(8.45,2.05,1.45,-.24,0),(10.5,1.46,1.24,-.22,0)],dark)
cloth('Dark insert',[(9.5,1.67,1.3,-.28,0),(11,1.58,1.28,-.31,0),(12,1.86,1.46,-.29,0),(12.64,1.79,1.12,-.26,0),(13.25,1.54,.9,-.15,0),(13.43,.51,.54,-.26,0)],dark)
cloth('Light jacket',[(8.4,2.24,1.65,-.22,.05),(8.46,2.24,1.65,-.22,.05),(10.45,1.74,1.48,-.28,.114),(11.92,2.11,1.65,-.26,.22),(12.5,2.3,1.42,-.2,.25),(13.15,2.18,1.08,-.18,.3),(13.35,1.56,.81,-.18,.4),(13.38,.41,.42,-.19,.76)],iv,True)
for a in [-1,1]:
 def sleeve(h,u,c,r):
  return lambda t:[a*u+r*sin(t),c-r*cos(t),h+a*r*sin(t)*.64-r*cos(t)*.33]
 loft('Jacket sleeve',[sleeve(*r) for r in [(9.93,4.16,-1.51,.41),(10,4.13,-1.46,.42),(10.85,3.48,-.66,.514),(11.12,3.21,-.29,.61),(11.26,3.15,-.24,.55),(12.18,2.3,-.18,.66),(12.97,1.68,-.18,.705),(13.13,1.48,-.18,.41),(13.19,1.41,-.18,.04)]],iv)
 egg('Shoe | conjecture',(a*1.67,-.99,.278),(.5,1.52,.4),dark)
 egg('Shoe heel',(a*1.67,-.24,.48),(.41,.66,.47),dark)
 line('Neckline',[(a*.36,-.67,13.36),(a*.33,-1.25,12.99),(a*.18,-1.73,12.4),(0,-1.79,12.08)],[.05,.056,.054,.02],dark)
 egg('Light motif',(a*.105,-1.81,12.08),(.14,.041,.045),pin,a*.41)
egg('Drop',(0,-1.81,11.98),(.033,.037,.14),pin)

def aim(o,at):o.rotation_euler=(mu.Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()
for loc,pow,size in [((-2,-3,3.6),180,2),((2,-2,1.9),48,2),((1,1.5,2.9),210,1.2)]:
 b.ops.object.light_add(type='AREA',location=loc);o=b.context.object;o.data.energy=pow;o.data.shape='DISK';o.data.size=size;aim(o,(0,0,1.35))
s.world=b.data.worlds.new('Gallery');s.world.color=(.15,.142,.132)
b.ops.object.camera_add();cam=b.context.object;s.camera=cam;cam.data.type='ORTHO'
s.render.engine='CYCLES';s.cycles.samples=10;s.cycles.use_denoising=True
def view(path,angle,h,size,w=420):
 cam.location=(3*sin(angle),-3*cos(angle),h+.13);aim(cam,(0,-.04,h));cam.data.ortho_scale=size
 s.render.resolution_x=w;s.render.resolution_y=int(w*1.25);s.render.filepath=str(P/('Renders/'+path+'.png'));b.ops.render.render(write_still=True)

view('Portrait/Front',0,1.51,.335,640)
view('FullBody/Front',0,.83,1.87,576)
view('Turnaround/Profile',-pi/2,.83,1.87,448)
view('Turnaround/Back',pi,.83,1.87,448)
view('Portrait/Study',-.82,1.44,.582,704)

b.ops.object.select_all(action='DESELECT')
arm=b.data.armatures.new('Study skeleton')
rig=b.data.objects.new('CM | rest skeleton',arm);s.collection.objects.link(rig)
b.context.view_layer.objects.active=rig;rig.select_set(True);b.ops.object.mode_set(mode='EDIT')
bones={}
def bone(n,h,t,p=None):
 q=arm.edit_bones.new(n);h=np.array(h)*.1;t=np.array(t)*.1;q.head=h;q.tail=t
 if p:q.parent=arm.edit_bones[p]
 bones[n]=(h,t)
bone('root',[0,0,0],[0,0,1])
bone('pelvis',[0,0,8],[0,0,9],'root')
for i,(a,c) in enumerate([(9,10.5),(10.5,12),(12,13.43),(13.43,14.46),(14.46,16.25)]):
 names=['pelvis','spine_01','spine_02','spine_03','neck_01','head']
 bone(names[i+1],[0,-.25,a],[0,-.25,c],names[i])
for side,A in [('l',1),('r',-1)]:
 def j(k):return J[side+'-'+k]
 def pair(n,h,t,p):bone(n+'_'+side,h,t,p if p in ['pelvis','head','spine_03'] else p+'_'+side)
 pair('clavicle',j('clavicle'),j('shoulder'),'spine_03')
 pair('upperarm',j('shoulder'),j('elbow'),'clavicle')
 pair('lowerarm',j('elbow'),j('hand'),'upperarm')
 pair('hand',j('hand'),j('finger-3-1'),'lowerarm')
 for i,name in enumerate(['thumb','index','middle','ring','pinky'],1):
  prev='hand'
  for k in range(1,4):
   key=f'finger-{i}-'
   pair(name+'_0'+str(k),j(key+str(k)),j(key+str(k+1)),prev);prev=name+'_0'+str(k)
 pair('thigh',j('upper-leg'),j('knee'),'pelvis')
 pair('calf',j('knee'),j('ankle'),'thigh')
 pair('foot',j('ankle'),j('foot-1'),'calf')
 pair('ball',j('foot-1'),j('foot-2'),'foot')
 pair('eye',[A*.299,-1.146,15.13],[A*.299,-1.28,15.13],'head')
bone('jaw',[0,-.47,14.92],[0,-1.29,14.24],'head')
b.ops.object.mode_set(mode='OBJECT');arm.display_type='STICK'
for o in objs:
 o.parent=rig
 v=np.array([tuple(q.co) for q in o.data.vertices])
 m=o.name.split('.')[0]
 rigid=None
 if m in ['Eye','Iris','Pupil','Catchlight']:rigid='eye_'+('l' if v[:,0].mean()>0 else 'r')
 elif m in ['Swept crown','Gathered hair','Comb ridge','Marcel wave','Brow','Lid']:rigid='head'
 elif m.startswith('Shoe'):rigid='foot_'+('l' if v[:,0].mean()>0 else 'r')
 elif m in ['Drop','Light motif']:rigid='spine_03'
 if rigid:o.vertex_groups.new(name=rigid).add(list(range(len(v))),1,'REPLACE')
 else:
  keys=[k for k in bones if k!='root' and not k.startswith('eye')]
  if m.startswith('Skirt'):keys=[k for k in keys if k.startswith(('thigh','pelvis','spine','calf'))]
  if m in ['Light jacket','Dark insert','Neckline']:keys=[k for k in keys if k.startswith(('pelvis','spine','clavicle','upperarm'))]
  ds=[]
  for k in keys:
   h,t=bones[k];d=t-h
   dist=np.linalg.norm(v-h-np.clip(((v-h)@d)/(d@d),0,1)[:,None]*d,axis=1)
   if k=='jaw':dist+=.014+np.maximum(v[:,2]-1.454,0)*4
   ds.append(dist)
  ds=np.array(ds).T;ids=ds.argsort(axis=1)[:,:4]
  scores=(.003+np.take_along_axis(ds,ids,1))**-5;scores/=scores.sum(axis=1)[:,None]
  groups=[o.vertex_groups.new(name=k) for k in keys]
  for idx,(row,ws) in enumerate(zip(ids,scores)):
   for c,w in zip(row,ws):groups[c].add([idx],float(w),'REPLACE')
 o.modifiers.new('Bind','ARMATURE').object=rig
s['Notice']='Digital historical reconstruction | provisional, no historical footage'
s.render.image_settings.file_format='PNG';b.context.preferences.filepaths.save_version=0
def save(n):b.ops.wm.save_as_mainfile(filepath=str(P/('Blender/'+n+'.blend')))
save('High_Poly')
for o in objs:
 for mod in o.modifiers:
  if mod.type=='SUBSURF':mod.levels=mod.render_levels=1 if o==body else 0
b.ops.export_scene.fbx(filepath=str(P/'UnrealEngine/FBX/Cherifa_Study.fbx'),object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,axis_forward='-Y',axis_up='Z',apply_unit_scale=True)
save('Cherifa_Messaadi')

rng=np.random.default_rng(1949)
for w in [1024,4096]:
 for kind in ['Wool','Skin']:
  h=rng.normal(0,.087,(w,w)).astype('f')
  if kind=='Wool':
   q=np.sin(np.arange(w,dtype='f')*2*pi*144/w)
   h+=.22*q[:,None]*q[None,:]
  else:
   for axis in (0,1):h=(h+np.roll(h,1,axis))*.65
  def write(key,values):
   img=b.data.images.new(kind+key,w,w,alpha=False)
   img.colorspace_settings.name='Non-Color'
   arr=np.ones((w,w,4),'f')
   for i,c in enumerate(values):arr[:,:,i]=c
   img.pixels.foreach_set(arr.ravel());img.filepath_raw=str(P/f'Textures/{kind}_{key}_{w}.png');img.file_format='PNG';img.save();b.data.images.remove(img)
  write('Height',[.5+h]*3)
  write('Roughness',[(.76 if kind=='Wool' else .52)+h*.49]*3)
  write('BaseColor',[(1+h*.16)*k for k in ((.84,.81,.76) if kind=='Wool' else (.72,.62,.56))])
  dx=(np.roll(h,1,1)-np.roll(h,-1,1))*.55;dy=(np.roll(h,1,0)-np.roll(h,-1,0))*.55
  norm=np.sqrt(1+dx**2+dy**2)
  write('NormalGL',[.5+.5*dx/norm,.5+.5*dy/norm,.5+.5/norm])

