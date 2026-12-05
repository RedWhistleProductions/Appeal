"""Original stylized beta humans. Python standard library; no downloaded geometry.
Meters, +Y up, face +Z. Run: python Generate_Humans.py [output folder].
"""
import json,struct,math,sys
from pathlib import Path
class GLB:
 def __init__(self):self.blob=bytearray();self.doc={'asset':{'version':'2.0','generator':'Appeal original Human v0.3 authoring'},'buffers':[{}],'bufferViews':[],'accessors':[]}
 def accessor(self,rows,kind,component=5126):
  width={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[kind];v=[x for row in rows for x in (row if isinstance(row,(tuple,list)) else [row])]
  while len(self.blob)%4:self.blob.append(0)
  start=len(self.blob);self.blob.extend(struct.pack('<'+('f' if component==5126 else 'H')*len(v),*v));view=len(self.doc['bufferViews']);self.doc['bufferViews'].append({'buffer':0,'byteOffset':start,'byteLength':len(self.blob)-start})
  a={'bufferView':view,'componentType':component,'count':len(v)//width,'type':kind}
  if kind=='VEC3':a.update(min=[min(v[k::3]) for k in range(3)],max=[max(v[k::3]) for k in range(3)])
  self.doc['accessors'].append(a);return len(self.doc['accessors'])-1
 def write(self,path):
  self.doc['buffers'][0]['byteLength']=len(self.blob);j=json.dumps(self.doc,separators=(',',':')).encode();j+=b' '*(-len(j)%4);b=bytes(self.blob);b+=b'\0'*(-len(b)%4)
  path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(struct.pack('<III',0x46546c67,2,28+len(j)+len(b))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(b),0x004e4942)+b)
def vec(a,b):return [a[k]-b[k] for k in range(3)]
def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def unit(v):
 n=math.sqrt(sum(x*x for x in v));return [x/n for x in v] if n>1e-12 else [0,1,0]
def mix(a,b,t):return [a[k]*(1-t)+b[k]*t for k in range(len(a))]
def clamp(x):return max(0,min(1,x))
def inverse(p):x,y,z=p;return [1,0,0,0,0,1,0,0,0,0,1,0,-x,-y,-z,1]
def quat(axis,angle):return [axis[0]*math.sin(angle/2),axis[1]*math.sin(angle/2),axis[2]*math.sin(angle/2),math.cos(angle/2)]
# Identical rest joint locations for both variants; bind rotations are identity.
RIG=[('Hips',(0,.92,0),None),('Spine',(0,1.10,0),'Hips'),('Chest',(0,1.35,0),'Spine'),('Neck',(0,1.51,0),'Chest'),('Head',(0,1.65,0),'Neck')]
for side,s in [('Left',-1),('Right',1)]:
 RIG += [(side+'_Shoulder',(s*.13,1.42,0),'Chest'),(side+'_UpperArm',(s*.25,1.42,0),side+'_Shoulder'),(side+'_Forearm',(s*.49,1.22,0),side+'_UpperArm'),(side+'_Hand',(s*.71,1.05,0),side+'_Forearm'),(side+'_UpperLeg',(s*.125,.9,0),'Hips'),(side+'_LowerLeg',(s*.125,.49,0),side+'_UpperLeg'),(side+'_Foot',(s*.125,.12,0),side+'_LowerLeg')]
# v0.3 adds 30 finger joints after the unchanged 19-joint v0.2 prefix.
FINGERS={}
for side,s in [('Left',-1),('Right',1)]:
 direction=[s*.8,-.6,0];width=[-s*.6,-.8,0];knuckle=[s*.79,.99,0]
 for finger,offset,length,radius in [('Index',.027,.072,.008),('Middle',.009,.080,.0085),('Ring',-.009,.074,.008),('Little',-.027,.058,.007)]:
  origin=[knuckle[k]+width[k]*offset for k in range(3)]
  FINGERS[(side,finger)]=(origin,direction,length,radius,width)
 origin=[knuckle[k]-direction[k]*.035+width[k]*.030 for k in range(3)]
 FINGERS[(side,'Thumb')]=(origin,unit([direction[k]*.25+width[k]*.85 for k in range(3)]),.060,.010,width)
 for finger in ['Thumb','Index','Middle','Ring','Little']:
  origin,direction,length,radius,width=FINGERS[(side,finger)]
  for segment,fraction in [(1,0),(2,.42),(3,.75)]:
   name=f'{side}_{finger}_{segment}';parent=side+'_Hand' if segment==1 else f'{side}_{finger}_{segment-1}'
   RIG.append((name,tuple(origin[k]+direction[k]*length*fraction for k in range(3)),parent))
JOINT={name:i for i,(name,_,_) in enumerate(RIG)}
MORPHS=['Body_Build','Shoulder_Width','Head_Width']
MATERIALS=[('Skin',[.66,.43,.29,1]),('Tunic',[.16,.30,.25,1]),('Trousers',[.18,.17,.14,1]),('Boots',[.12,.075,.045,1]),('Hair',[.12,.065,.035,1]),('Eye_White',[.86,.84,.76,1]),('Iris',[.10,.19,.12,1]),('Belt',[.24,.12,.055,1])]
class Geometry:
 def __init__(self):self.p=[];self.uv=[];self.j=[];self.w=[];self.d=[[],[],[]];self.faces=[]
 def vertex(self,p,uv,weights,region,center=None):
  i=len(self.p);self.p.append(p);self.uv.append(uv);weights=[(JOINT[k],v) for k,v in weights if v>1e-8];total=sum(v for _,v in weights)
  assert len(weights)<=4 and total>0
  self.j.append([k for k,v in weights]+[0]*(4-len(weights)));self.w.append([v/total for k,v in weights]+[0]*(4-len(weights)))
  body=[0,0,0];shoulder=[0,0,0];head=[0,0,0]
  if region=='torso':body=[p[0]*.18,0,p[2]*.12];shoulder=[p[0]*.18*clamp((p[1]-1.15)/.25),0,0]
  if region in ('arm','leg') and center is not None:body=[(p[k]-center[k])*.12 for k in range(3)]
  if region=='head':head=[p[0]*.16,0,0]
  for target,delta in zip(self.d,[body,shoulder,head]):target.append(delta)
  return i
 def tri(self,a,b,c,material):
  if sum(v*v for v in cross(vec(self.p[b],self.p[a]),vec(self.p[c],self.p[a])))>1e-16:self.faces.append(((a,b,c),material))
 def normals(self,positions=None):
  p=positions or self.p;n=[[0,0,0] for _ in p]
  for (a,b,c),mat in self.faces:
   normal=cross(vec(p[b],p[a]),vec(p[c],p[a]))
   for i in (a,b,c):n[i]=[n[i][k]+normal[k] for k in range(3)]
  return [unit(v) for v in n]
 def rings(self,stations,weights,material,region,segments=16):
  # Elliptical rings in planes perpendicular to the centerline.
  rings=[]
  for r,(center,rx,rz) in enumerate(stations):
   before=stations[max(0,r-1)][0];after=stations[min(len(stations)-1,r+1)][0];tangent=unit(vec(after,before));axis=unit(cross(tangent,[0,0,1]));depth=unit(cross(axis,tangent));ring=[]
   for j in range(segments):
    angle=2*math.pi*j/segments;p=[center[k]+axis[k]*rx*math.cos(angle)+depth[k]*rz*math.sin(angle) for k in range(3)]
    ring.append(self.vertex(p,[j/segments,r/(len(stations)-1)],weights(r,center),region,center))
   rings.append(ring)
  for r in range(len(rings)-1):
   mat=material(r,stations[r][0]) if callable(material) else material
   for j in range(segments):
    k=(j+1)%segments;a,b,c,d=rings[r][j],rings[r][k],rings[r+1][k],rings[r+1][j]
    self.tri(a,c,b,mat);self.tri(a,d,c,mat)
  for end,flip in [(0,True),(-1,False)]:
   center=stations[end][0];mid=self.vertex(center,[.5,.5],weights(end,center),region,center);mat=material(end,center) if callable(material) else material
   for j in range(segments):
    a,b=rings[end][j],rings[end][(j+1)%segments];self.tri(mid,a,b,mat) if flip else self.tri(mid,b,a,mat)
 def sphere(self,center,radii,material,joint,region='head',segments=16,rows=10,cap=math.pi):
  # UV sphere with explicit poles and outward triangle winding.
  north=self.vertex([center[0],center[1]+radii[1],center[2]],[.5,0],[(joint,1)],region);rings=[]
  for r in range(1,rows+1):
   theta=cap*r/(rows+1 if cap==math.pi else rows);ring=[]
   for j in range(segments):
    phi=2*math.pi*j/segments;p=[center[0]+radii[0]*math.sin(theta)*math.cos(phi),center[1]+radii[1]*math.cos(theta),center[2]+radii[2]*math.sin(theta)*math.sin(phi)]
    ring.append(self.vertex(p,[j/segments,theta/math.pi],[(joint,1)],region))
   rings.append(ring)
  for j in range(segments):self.tri(north,rings[0][(j+1)%segments],rings[0][j],material)
  for r in range(rows-1):
   for j in range(segments):
    k=(j+1)%segments;a,b,c,d=rings[r][j],rings[r][k],rings[r+1][k],rings[r+1][j];self.tri(a,b,c,material);self.tri(a,c,d,material)
  if cap==math.pi:
   south=self.vertex([center[0],center[1]-radii[1],center[2]],[.5,1],[(joint,1)],region)
   for j in range(segments):self.tri(rings[-1][j],rings[-1][(j+1)%segments],south,material)
def torso_weights(r,p):
 y=p[1]
 if y<=1.1:t=clamp((y-.92)/.18);return [('Hips',1-t),('Spine',t)]
 t=clamp((y-1.1)/.25);return [('Spine',1-t),('Chest',t)]
def build(output,female=False):
 mesh=Geometry();mat={name:i for i,(name,_) in enumerate(MATERIALS)}
 stations=[([0,.82,0],.205 if female else .19,.115),([0,.94,0],.21 if female else .19,.125),([0,1.08,0],.165 if female else .185,.115),([0,1.22,0],.195 if female else .225,.135),([0,1.36,0],.225 if female else .255,.14),([0,1.45,0],.19 if female else .215,.105)]
 mesh.rings(stations,torso_weights,mat['Tunic'],'torso',20)
 mesh.rings([([0,.98,0],.197,.126),([0,1.025,0],.185,.12)],torso_weights,mat['Belt'],'torso',20)
 mesh.rings([([0,1.44,0],.064,.062),([0,1.55,0],.056,.055)],lambda r,p:[('Neck',1)],mat['Skin'],'head',14)
 mesh.sphere([0,1.68,0],[.121,.168,.119],mat['Skin'],'Head',segments=20,rows=14)
 # Readable, simple facial geometry; no skin-image atlas is implied.
 mesh.sphere([0,1.675,.115],[.025,.042,.035],mat['Skin'],'Head',segments=12,rows=8)
 for s in [-1,1]:
  mesh.sphere([s*.122,1.68,-.005],[.024,.045,.020],mat['Skin'],'Head',segments=10,rows=8)
  mesh.sphere([s*.046,1.72,.106],[.023,.014,.012],mat['Eye_White'],'Head',segments=12,rows=8)
  mesh.sphere([s*.046,1.72,.116],[.010,.010,.004],mat['Iris'],'Head',segments=12,rows=8)
  mesh.sphere([s*.046,1.75,.103],[.031,.007,.012],mat['Hair'],'Head',segments=12,rows=6)
 mesh.sphere([0,1.612,.111],[.030,.006,.009],mat['Hair'],'Head',segments=12,rows=6)
 mesh.sphere([0,1.685,-.004],[.128,.174,.125],mat['Hair'],'Head',segments=20,rows=7,cap=1.12)
 if female:mesh.sphere([0,1.73,-.135],[.081,.073,.071],mat['Hair'],'Head',segments=14,rows=10)
 for side,s in [('Left',-1),('Right',1)]:
  mesh.sphere([s*.245,1.42,0],[.09,.095,.09],mat['Tunic'],side+'_UpperArm',region='arm',segments=14,rows=9)
  arm=[]
  for t in [0,.13,.27,.40,.50,.60,.73,.86,1]:
   if t<=.5:center=mix([s*.245,1.42,0],[s*.49,1.22,0],t*2)
   else:center=mix([s*.49,1.22,0],[s*.71,1.05,0],(t-.5)*2)
   radius=.085*(1-t)+.042*t;arm.append((center,radius,radius*.92))
  def arms(r,p):
   t=clamp((abs(p[0])-.245)/(.71-.245));lower=clamp((t-.34)/.30);hand=clamp((t-.87)/.13)
   return [(side+'_UpperArm',(1-lower)*(1-hand)),(side+'_Forearm',lower*(1-hand)),(side+'_Hand',hand)]
  mesh.rings(arm,arms,lambda r,p:mat['Tunic'] if abs(p[0])<.37 else mat['Skin'],'arm',14)
  mesh.rings([([s*.70,1.058,0],.025,.020),([s*.745,1.025,0],.038,.021),([s*.79,.99,0],.039,.018)],lambda r,p:[(side+'_Hand',1)],mat['Skin'],'hand',14)
  for finger in ['Thumb','Index','Middle','Ring','Little']:
   origin,direction,length,radius,width=FINGERS[(side,finger)]
   stations=[]
   for t in [0,.16,.30,.42,.55,.68,.75,.88,.98,1]:
    center=[origin[k]+direction[k]*length*t for k in range(3)]
    shape=1-.22*t if t<.85 else .813*math.sqrt(max(.08,1-((t-.85)/.15)**2))
    stations.append((center,radius*shape,radius*shape))
   def finger_weights(r,p):
    t=sum((p[k]-origin[k])*direction[k] for k in range(3))/length
    first=clamp((t-.30)/.24);second=clamp((t-.65)/.24)
    return [(f'{side}_{finger}_1',1-first),(f'{side}_{finger}_2',first*(1-second)),(f'{side}_{finger}_3',first*second)]
   mesh.rings(stations,finger_weights,mat['Skin'],'finger',8)
  leg=[]
  for y,rx,rz in [(.89,.095,.11),(.79,.105,.11),(.66,.093,.10),(.55,.078,.084),(.49,.071,.078),(.41,.081,.085),(.30,.071,.08),(.20,.059,.067),(.12,.053,.059)]:leg.append(([s*.125,y,0],rx,rz))
  def legs(r,p):
   lower=clamp((.59-p[1])/.20);foot=clamp((.22-p[1])/.10)
   return [(side+'_UpperLeg',(1-lower)*(1-foot)),(side+'_LowerLeg',lower*(1-foot)),(side+'_Foot',foot)]
  mesh.rings(leg,legs,lambda r,p:mat['Boots'] if p[1]<.32 else mat['Trousers'],'leg',16)
  mesh.sphere([s*.125,.08,.067],[.081,.080,.145],mat['Boots'],side+'_Foot',region='shoe',segments=16,rows=9)
 normals=mesh.normals();target_normals=[mesh.normals([[p[k]+d[k] for k in range(3)] for p,d in zip(mesh.p,target)]) for target in mesh.d]
 g=GLB();a=g.accessor;primitives=[]
 for slot,(name,color) in enumerate(MATERIALS):
  selected=[tri for tri,material in mesh.faces if material==slot];used=sorted({i for tri in selected for i in tri});remap={old:new for new,old in enumerate(used)}
  attrs={'POSITION':a([mesh.p[i] for i in used],'VEC3'),'NORMAL':a([normals[i] for i in used],'VEC3'),'TEXCOORD_0':a([mesh.uv[i] for i in used],'VEC2'),'JOINTS_0':a([mesh.j[i] for i in used],'VEC4',5123),'WEIGHTS_0':a([mesh.w[i] for i in used],'VEC4')}
  targets=[{'POSITION':a([mesh.d[m][i] for i in used],'VEC3'),'NORMAL':a([[target_normals[m][i][k]-normals[i][k] for k in range(3)] for i in used],'VEC3')} for m in range(len(MORPHS))]
  primitives.append({'attributes':attrs,'indices':a([remap[i] for tri in selected for i in tri],'SCALAR',5123),'material':slot,'targets':targets})
 nodes=[]
 for name,pos,parent in RIG:
  origin=RIG[JOINT[parent]][1] if parent else (0,0,0);nodes.append({'name':name,'translation':vec(pos,origin)})
 for i,(name,pos,parent) in enumerate(RIG):
  if parent:nodes[JOINT[parent]].setdefault('children',[]).append(i)
 nodes.append({'name':'Human_Mesh','mesh':0,'skin':0})
 animations=[]
 def clip(name,duration,channels):
  samplers=[];out=[]
  for joint,path,values in channels:
   times=[duration*i/(len(values)-1) for i in range(len(values))];samplers.append({'input':a(times,'SCALAR'),'output':a(values,{'rotation':'VEC4','translation':'VEC3','scale':'VEC3'}[path]),'interpolation':'LINEAR'});out.append({'sampler':len(samplers)-1,'target':{'node':JOINT[joint],'path':path}})
  animations.append({'name':name,'samplers':samplers,'channels':out})
 clip('Idle',2,[('Chest','scale',[[1,1,1],[1.018,1,1.025],[1,1,1]]),('Head','rotation',[quat([0,1,0],x) for x in [0,.025,0,-.025,0]])])
 clip('Wave',2,[('Right_UpperArm','rotation',[quat([0,0,1],x) for x in [0,.65,1.5,1.5,1.5,.65,0]]),('Right_Forearm','rotation',[quat([0,0,1],x) for x in [0,.35,.45,.85,.35,.35,0]]),('Right_Hand','rotation',[quat([0,1,0],x) for x in [0,0,-.3,.3,-.3,0,0]])])
 channels=[]
 for side,phase in [('Left',1),('Right',-1)]:
  channels += [(side+'_UpperLeg','rotation',[quat([1,0,0],x*phase) for x in [0,.42,0,-.42,0]]),(side+'_LowerLeg','rotation',[quat([1,0,0],x) for x in ([0,.1,.55,.1,0] if phase==1 else [.55,.1,0,.1,.55])]),(side+'_UpperArm','rotation',[quat([1,0,0],x*-phase) for x in [0,.2,0,-.2,0]])]
 channels += [('Hips','translation',[[0,.92,0],[0,.94,0],[0,.92,0],[0,.94,0],[0,.92,0]])]
 clip('Walk_InPlace',1,channels)
 finger_channels=[]
 for side,sign in [('Left',-1),('Right',1)]:
  for finger in ['Thumb','Index','Middle','Ring','Little']:
   width=FINGERS[(side,finger)][4]
   for segment,angle in [(1,.65),(2,.90),(3,.75)]:
    if finger=='Thumb':angle*=.65
    finger_channels.append((f'{side}_{finger}_{segment}','rotation',[quat(width,-sign*angle*t) for t in [0,.35,1,.35,0]]))
 clip('Hand_Open_Close',2,finger_channels)
 mats=[{'name':name,'pbrMetallicRoughness':{'baseColorFactor':color if not(female and name=='Tunic') else [.23,.28,.42,1],'metallicFactor':0,'roughnessFactor':.85},'doubleSided':True} for name,color in MATERIALS]
 g.doc.update(nodes=nodes,skins=[{'name':'Appeal_Human_v0_3','joints':list(range(len(RIG))),'skeleton':0,'inverseBindMatrices':a([inverse(pos) for name,pos,parent in RIG],'MAT4')}],meshes=[{'name':'Female_v0_3' if female else 'Male_v0_3','weights':[0]*len(MORPHS),'extras':{'targetNames':MORPHS},'primitives':primitives}],materials=mats,animations=animations,scenes=[{'name':'Human','nodes':[0,len(nodes)-1]}],scene=0)
 name='Female_v0_3.glb' if female else 'Male_v0_3.glb';g.write(output/'Exports'/name)
 bounds=[[min(p[k] for p in mesh.p) for k in range(3)],[max(p[k] for p in mesh.p) for k in range(3)]]
 return {'file':'Exports/'+name,'vertices_before_material_split':len(mesh.p),'exported_vertices':sum(g.doc['accessors'][p['attributes']['POSITION']]['count'] for p in primitives),'triangles':len(mesh.faces),'bounds_meters':bounds,'blended_vertices':sum(sum(w>0 for w in weights)>1 for weights in mesh.w)}
if __name__=='__main__':
 output=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent;output.mkdir(parents=True,exist_ok=True)
 assets=[build(output,False),build(output,True)]
 manifest={'version':'Human_v0_3','license':'CC0-1.0','provenance':'Original procedurally authored geometry; no downloaded model or textures','units':'meters','up':'+Y','forward':'+Z','root_origin':'ground centered','compatibility':'Retains v0.2 first 19 joints/rest positions, material slots, morph names and original three clips; adds 30 finger joints and Hand_Open_Close. Separate candidate, not a runtime replacement.','rig':[{'name':name,'parent':parent,'bind_world_position':pos} for name,pos,parent in RIG],'materials':[{'slot':i,'name':name} for i,(name,color) in enumerate(MATERIALS)],'morphs':MORPHS,'clips':{'Idle':2,'Wave':2,'Walk_InPlace':1,'Hand_Open_Close':2},'assets':assets,'limits':['Separate overlapping surfaces at shoulders/hips; not a unified sculpt topology','49-joint additive rig; finger curl is a deformation demonstration, not approved tool-grip contacts','Walk_InPlace is a deformation demonstrator, not foot-contact-polished locomotion','Per-surface UVs are for simple materials; no unified skin/clothing atlas','No facial animation morphs; no wardrobe adaptation guarantee']}
 (output/'manifest.json').write_text(json.dumps(manifest,indent=2));print(json.dumps(assets,indent=2))
