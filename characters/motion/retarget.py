from scipy.spatial.transform import Rotation
from scipy.ndimage import gaussian_filter1d
import numpy as np,json
from pathlib import Path
lines=Path('swing.bvh').read_text().splitlines()
stack=[];bones={}
for i,line in enumerate(lines):
 t=line.strip().split()
 if not t:continue
 if t[0] in ('ROOT','JOINT','End'):stack.append(t[1])
 if t[0]=='}':stack.pop()
 if t[0]=='OFFSET' and stack[-1]!='Site':bones[stack[-1]]=(stack[-2] if len(stack)>1 else None,np.array(t[1:],float))
 if line.startswith('Frame Time'):break
data=np.loadtxt(lines[i+2:])
rot={};p={}
for j,(name,(parent,offset)) in enumerate(bones.items()):
 r=Rotation.from_euler('ZYX',data[:,3+j*3:6+j*3],degrees=True)
 rot[name]=rot[parent]*r if parent else r
 p[name]=p[parent]+rot[parent].apply(offset) if parent else data[:,:3]
m=lambda k:(p['Left'+k]+p['Right'+k])/2
x=p['RightFoot'][0]-p['LeftFoot'][0];x[1]=0;x/=np.linalg.norm(x)
y=np.array([0,1,0]);z=np.cross(y,x)
origin=m('Foot')[0].copy();origin[1]-=1.6
for k in p:p[k]=gaussian_filter1d((p[k]-origin)@np.array([x,y,z]).T*.055,1.9,axis=0)
# Resample a single take. Remove initial stance and align the wrist crossing.
from scipy.interpolate import PchipInterpolator
import hashlib
assert hashlib.sha256(Path('swing.bvh').read_bytes()).hexdigest()=='f808d01556c4e8f2cf11422a88579f6b30536adf7ed0d5cbed652e82ad3baf7d'
t=np.arange(188)*.01
frames=PchipInterpolator([0,.20,.91,1.25,1.87],[124,159,257,326,414])(t)
def sample(x):return np.interp(frames,np.arange(len(x)),x)
def angle(k):
 a=p['Right'+k]-p['Left'+k]
 return sample(np.unwrap(np.arctan2(a[:,2],a[:,0])))
shoulders=p['RightArm']-p['LeftArm']
side=sample(np.arctan2(shoulders[:,1],np.linalg.norm(shoulders[:,[0,2]],axis=1)))
hands=np.array([sample(q) for q in m('Hand').T])
# The captured wrists are above the grip. Correct the pose at ball contact.
grip=(hands-hands[:,125,None])*np.array([[1.21],[1.22],[1.28]])+np.array([[0],[.8],[.36]])
grip+=(np.array([[0],[.8],[.36]])-grip[:,0,None])*np.exp(-(t/.34)**4)
grip[2]+=.235*np.minimum(1,np.abs(angle("Arm")/1.35))**2*np.minimum(1,(t/.3)**2)
hips=sample(p['Hips'][:,0])
shift=(hips-hips[0])*.53
chest=sample(m('Arm')[:,0])*.62
rise=sample(m('Arm')[:,1])-1.29
heel=np.clip((sample(p['RightFoot'][:,1])-.091)*6.5,0,.84)
tracks=np.stack([shift,angle('Arm'),angle('UpLeg'),side,chest,rise,heel,*grip],1)
block='// CMU Graphics Lab 64_01, 100 Hz, 1e-4 units. See players-license.txt.\nconst golfTake='+json.dumps(np.rint(tracks*1e4).astype(int).tolist(),separators=(',',':'))+';\n'
path=Path('app/src/main/assets/stadium.js')
s=path.read_text()
a=s.index('// CMU Graphics Lab 64_01')
b=s.index('// Club orientation',a)
path.write_text(s[:a]+block+s[b:])
