"""Rebuild with blender -b --factory-startup --python-exit-code 1 -P tools/venues/build.py"""
import bpy, bmesh, json, math
from pathlib import Path
from mathutils import Matrix, Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
out=Path('app/src/main/assets')
models={}
colors={
'steel':'75878a','ivory':'eee9d9','bronze':'be9151','pine':'13473f','slate':'26393d',
'walnut':'866245','deck':'baa58c','glass':'456675','rubber':'242a2c','stone':'d9cdb6',
'light':'fff5c9','turf':'40734b','red':'b75339','blue':'365575','seat':'337069'}
mats={}
for k,h in colors.items():
    m=bpy.data.materials.new(k)
    m.diffuse_color=[(int(h[i:i+2],16)/255)**2.2 for i in (0,2,4)]+[1]
    mats[k]=m
def begin(name,offset):
    global model,coll
    model=models[name]=dict(mesh=[],boxes=[],seats=[])
    coll=bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    coll.instance_offset=(offset,0,0)
def part(label,c,p,size,bevel=0,solid=False,angle=0,wheel=False):
    x,y,z=p
    w,h,d=size
    bm=bmesh.new()
    if wheel:
        bmesh.ops.create_cone(bm,cap_ends=True,segments=16,radius1=h/2,radius2=h/2,depth=w,matrix=Matrix.Rotation(math.pi/2,4,'Y'))
    else:
        bmesh.ops.create_cube(bm,size=1)
        bm.transform(Matrix.Diagonal((w,d,h,1)))
    if bevel:
        bmesh.ops.bevel(bm,geom=list(bm.edges),offset=bevel,segments=2,profile=.5,affect='EDGES')
    mesh=bpy.data.meshes.new(label)
    bm.to_mesh(mesh)
    bm.free()
    obj=bpy.data.objects.new(label,mesh)
    coll.objects.link(obj)
    obj.location=(x+coll.instance_offset.x,-z,y)
    obj.rotation_euler.x=angle
    mesh.materials.append(mats[c])
    mesh.calc_loop_triangles()
    points=[]
    for v in mesh.vertices:
        a,b,e=Matrix.Rotation(angle,3,'X') @ v.co
        points.append([round(q*1000) for q in (x+a,y+e,z-b)])
    model['mesh'].append([c,points,[list(t.vertices) for t in mesh.loop_triangles]])
    if solid:
        assert not angle
        model['boxes'].append([x,y,z,w,h,d])
        obj['ball_collision']=True
begin('Stand',0)
def fixed(label,c,x,y,z,w,h,d):
    part(label,c,(x,y,z),(w,h,d),solid=True)
for row in range(3):
    y=.42+.52*row
    z=1.28-row*1.28
    fixed('Tier '+str(row+1),'slate',0,(y-.65)/2,z,7.36,y+.65,1.28)
    fixed('Tread','deck',0,y+.024,z,7.36,.048,1.28)
    for i in range(8):
        x=(i-3.5)*.88
        model['seats'].append([round(x,3),round(y+.05,3),round(z-.15,3)])
        fixed('Seat','seat',x,y+.44,z-.12,.56,.09,.46)
        fixed('Back','pine',x,y+.69,z-.36,.56,.48,.07)
        fixed('Seat bracket','steel',x,y+.22,z-.19,.095,.42,.12)
    for side in (-1,1):
        for j in range(3):
            top=y+.05-(2-j)*.52/3
            fixed('Stair','steel',side*4,(top-.65)/2,z+(1-j)*1.28/3,.64,top+.65,1.28/3)
        for k in (0,.43):
            fixed('Handrail','ivory',side*4.32,y+.61+k,z,.045,.04,1.28)
        fixed('Railing post','steel',side*4.32,y+.51,z,.052,1.05,.052)
for x in (-4.2,4.2):
    for z in (-1.88,1.88):
        fixed('Column','ivory',x,1.95,z,.115,4.8,.115)
for x in (-2.5,0,2.5):
    fixed('Back support','steel',x,2.75,-1.92,.08,3.05,.08)
fixed('Rear screen','pine',0,2.08,-1.965,8.52,1.21,.08)
fixed('Canopy','ivory',0,4.37,0,9.24,.15,4.8)
fixed('Gutter','pine',0,4.25,2.38,9.24,.28,.1)
fixed('Gold trim','bronze',0,4.17,2.44,9.24,.035,.025)
for i in range(-5,6):
    fixed('Roof rib','steel',i*.81,4.245,0,.054,.11,4.55)
fixed('Front fascia','pine',0,.52,1.98,7.52,1.19,.12)
fixed('Trim','bronze',0,1.07,2.05,7.54,.052,.026)
for x in (-2.8,-1.4,0,1.4,2.8):
    part('Pennant','ivory',(x,.77,2.05),(.026,.38,.015))
    part('Pennant','bronze',(x+.107,.89,2.05),(.19,.132,.015))
begin('Clubhouse',23)
part('Foundation','stone',(0,-.7,0),(16,2.1,9.6))
part('Pavilion','ivory',(0,2.4,-.8),(15.5,4.2,7.5))
part('Gallery','glass',(0,2.34,2.985),(14.6,3.54,.12))
for i in range(-6,7):
    part('Mullion','slate',(i*1.2,2.35,3.07),(.075,3.58,.08))
    part('Louvre','walnut',(i*1.2,3.91,3.18),(.14,.36,.25))
for y in (.63,3.12,4.08):
    part('Transom','slate',(0,y,3.07),(14.7,.1,.09))
for x in (-7.27,-4.8,-2.4,0,2.4,4.8,7.27):
    part('Terrace column','walnut',(x,2.27,4.33),(.18,4,.18))
    part('Plinth','stone',(x,.69,4.33),(.31,.77,.31))
for j in range(2):
    k=1 if j else -1
    part('Slate roof','slate',(0,5.25,k*2.52),(16.88,.21,5.43),angle=k*.326)
    part('Fascia','walnut',(0,4.29,k*5.08),(16.92,.25,.23))
    for f in range(1,5):
        part('Gable','walnut',(0,4.36+.36*f,0),(15.4,.40,9.6-f*1.88))
    part('Chimney','stone',(k*5.5,5.71,-1.6),(.61,1.65,.9))
    part('Cap','slate',(k*5.5,6.56,-1.6),(.75,.13,1.03))
    for i in range(5):
        part('Side window','glass',(k*7.77,2.3,-3.6+1.3*i),(.08,2.44,1))
        part('Sill','walnut',(k*7.84,1.05,-3.6+1.3*i),(.21,.105,1.1))
for j in range(3):
    part('Entry step','deck',(0,.286-j*.12,4.93+j*.33),(4.16,.13,.36))
for i in range(9):
    part('Rear glazing','glass',((i-4)*1.65,2.28,-4.59),(1.36,2.91,.09))
begin('Cart',39)
for x in (-.57,.57):
    for z in (-.78,.78):
        part('Tyre','rubber',(x,.235,z),(.177,.47,.47),.028,wheel=True)
        for r,c,w in ((.30,'steel',.185),(.185,'slate',.194),(.085,'ivory',.203)):
            part('Hub',c,(x,.235,z),(w,r,r),wheel=True)
    for z in (-.65,.67):
        part('Pillar','slate',(x,1.245,z),(.042,1.33,.047),angle=.13 if z>0 else 0)
    part('Headlamp','light',(x*.73,.61,1.125),(.23,.095,.041),.015)
    part('Taillamp','red',(x*.76,.56,-1.065),(.14,.09,.04))
    part('Handle','slate',(x,.88,-.25),(.036,.054,.48))
part('Chassis','slate',(0,.345,0),(1.13,.14,2.18),.04)
part('Cowling','ivory',(0,.589,.85),(1.17,.392,.55),.098)
part('Dash','slate',(0,.834,.65),(1.12,.1,.26),.035)
part('Bench base','ivory',(0,.54,-.54),(1.165,.46,1.04),.056)
part('Seat','deck',(0,.786,-.264),(1.1,.13,.51),.056)
part('Backrest','deck',(0,1.05,-.51),(1.1,.51,.13),.06,angle=-.12)
part('Steering column','slate',(-.285,.91,.419),(.044,.46,.046),angle=.6)
part('Steering wheel','rubber',(-.285,1.1,.29),(.34,.04,.255),.018,angle=.45)
part('Sun roof','ivory',(0,1.931,0),(1.41,.10,1.89),.044)
part('Luggage rack','slate',(0,.74,-1.03),(1.2,.09,.33))
for x,c in ((-.23,'pine'),(.23,'blue')):
    part('Bag',c,(x,1.06,-.88),(.31,.72,.28),.07)
    for j in range(4):
        h=.19+.056*(j%3)
        part('Shaft','steel',(x-.09+.057*j,1.39+h/2,-.89),(.017,h,.017))
        part('Club head','slate',(x-.06+.057*j,1.39+h,-.89),(.082,.043,.05))
begin('Bay',45)
part('Raised pad','stone',(0,.017,0),(3.4,.034,2.3))
part('Hitting mat','turf',(0,.047,0),(2.87,.025,1.92))
part('Roof','pine',(0,2.48,-.74),(3.4,.12,1.42))
for side in (-1,1):
    part('Post','steel',(side*1.58,1.25,-1.28),(.089,2.5,.09))
    part('Divider','pine',(side*1.55,.47,-.09),(.066,.89,1.92),.024)
    part('Top rail','ivory',(side*1.55,.94,-.09),(.085,.061,1.98))
    part('Brace','steel',(side*1.58,2.12,-.91),(.06,.89,.06),angle=-.85)
part('Light','light',(0,2.4,-.72),(1.33,.045,.23))
part('Tray','rubber',(1.19,.08,0),(.32,.08,.91))
for i in range(4):
    for j in range(3):
        part('Practice ball','ivory',(1.12+j*.056,.143,i*.057-.09),(.043,.043,.043),.015)
part('Ball dispenser','slate',(-1.22,.42,-.8),(.246,.78,.28))
part('Display','glass',(-1.22,.66,-.648),(.21,.21,.03))
for k in range(7):
    part('Slat','walnut',(0,.37+.12*k,-1.29),(3.1,.087,.05))
Path('character-build').mkdir(exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path('character-build/Venues.blend').resolve()),compress=True)
(out/'venue-models.js').write_text('globalThis.RangeVenues='+json.dumps(dict(colors=colors,models=models),separators=(',',':'))+';\n')
print({k:sum(len(t) for c,p,t in v['mesh']) for k,v in models.items()})
