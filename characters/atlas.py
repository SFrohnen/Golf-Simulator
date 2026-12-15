"""Run in Blender with the CC0 archive folders extracted beside this script."""
import bpy,numpy as np
from pathlib import Path
base=Path(__file__).parent
def read(pattern,n):
    img=bpy.data.images.load(str(next(base.glob(pattern))))
    img.colorspace_settings.name='Non-Color'
    img.scale(n,n)
    a=np.empty(4*n*n,np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(n,n,4)[:,:,:3].copy()
def save(a,name):
    n=len(a)
    img=bpy.data.images.new(name,n,n,alpha=False)
    img.colorspace_settings.name='Non-Color'
    rgba=np.ones((n,n,4),np.float32)
    rgba[:,:,:3]=np.clip(a,0,1)
    img.pixels.foreach_set(rgba.ravel())
    img.file_format='JPEG'
    img.filepath_raw=str(base/'kit'/name)
    img.save(quality=94)
    bpy.data.images.remove(img)
def compose(a,b,c,d):
    return np.vstack([np.hstack([a,b]),np.hstack([c,d])])
n=1024
skin=read('skins/young_caucasian_male/*diffuse.png',n)
polo=read('clothes/*polo*/Polo_Base_Color.png',n)
pants=read('clothes/male_casualsuit01/*diffuse.png',n)
shoes=read('clothes/shoes05/*diffuse.png',n)
polo=np.mean(polo,2,keepdims=True)*np.array([1.62,1.62,1.62])
pants=np.mean(pants,2,keepdims=True)*np.array([2.35,2.35,2.35])
colors=compose(skin,polo,pants,shoes)
colors[:16,:16]=1
save(colors,'tour-color.jpg')
n=512
def bump(a,strength):
    h=a.reshape(n,2,n,2,3).mean((1,3,4))
    x,y=[strength*(np.roll(h,1,k)-np.roll(h,-1,k)) for k in (1,0)]
    return .5+.5*np.stack([x,y,np.ones_like(x)],2)/np.sqrt(1+x*x+y*y)[:,:,None]
norm=compose(bump(skin,.6),read('clothes/*polo*/Polo_Normal_OpenGL.png',n),read('clothes/male_casualsuit01/*normal.png',n),bump(shoes,.78))
norm[:8,:8]=[.5,.5,1]
save(norm,'tour-normal.jpg')
rough=compose(.49+.12*(1-skin[::2,::2]),.4+.46*read('clothes/*polo*/Polo_Roughness.png',n),.65+.19*read('clothes/male_casualsuit01/*ao.png',n),.56+.21*shoes[::2,::2])
rough[:8,:8]=.74
save(rough,'tour-rough.jpg')
