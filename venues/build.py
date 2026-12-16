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
# Compact shells with separate front (+Z) and rear elevations. The runtime
# extends the base vertices below the local terrain. Metres, not survey data.
def panel(name,mat,points):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([(x,-z,y) for x,y,z in points],[],[list(range(len(points)))])
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    obj.location.x=coll.instance_offset.x
    coll.objects.link(obj)
    mesh.materials.append(mats[mat])
    mesh.calc_loop_triangles()
    model['mesh'].append([mat,[[round(a*1000) for a in v] for v in points],[list(t.vertices) for t in mesh.loop_triangles]])
def face(mat,x,z,y,w,h):
    panel('Facade • '+mat,mat,[(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y+h,z),(x-w/2,y+h,z)])
def hip(x,z,w,d,y,rise,mat='slate',cut=.28):
    p=[(x+w*i/2,y,z+d*j/2) for i,j in [(-1,1),(1,1),(1,-1),(-1,-1)]]
    a=(x-w/2+d*cut,y+rise,z)
    b=(x+w/2-d*cut,y+rise,z)
    for vs in [[p[0],p[1],b,a],[p[1],p[2],b],[p[2],p[3],a,b],[p[3],p[0],a]]:
        panel('Roof plane',mat,vs)
    part('Fascia','walnut',(x,y-.075,z),(w,.15,d))
def block(w,d,base,eave,material='ivory'):
    part('Main volume',material,(0,(eave+base)/2,0),(w,eave-base,d))
def glass(w,d,y,h,n,trim=True):
    for side in [1,-1]:
        for i in range(n):
            x=w*((i+.5)/n-.5)
            if trim:face('walnut',x,side*(d/2+.033),y-.09,w/n*.9,h+.18)
            face('glass' if i%4!=1 else 'slate',x,side*(d/2+.06),y,w/n*.79,h)
    for s in [-1,1]:
        for i in range(3):
            z=d*(i-1)/3
            a=s*(w/2+.04)
            panel('End windows','glass',[(a,y,z-d*.11),(a,y,z+d*.11),(a,y+h,z+d*.11),(a,y+h,z-d*.11)])
def veranda(w,d,y,depth,n,mat='ivory'):
    z=(d+depth)/2
    part('Terrace','deck',(0,.09,z),(w,.21,depth+.2))
    part('Veranda shade',mat,(0,y,z),(w+.3,.23,depth+.4))
    for i in range(n):
        part('Pier','walnut',((w-.42)*(i/(n-1)-.5),y*.5,d/2+depth-.2),(.18,y,.18))
    face('pine',0,d/2+depth+.21,y-.18,w+.32,.23)
    face('bronze',0,d/2+depth+.21,1.08,w,.06)
begin('Eagle',110)
block(48,18,-1,7.8,'stone')
hip(0,0,49.5,20,7.8,4.2,cut=.18)
glass(48,18,.48,2.4,13)
glass(48,18,4,2.1,14,False)
veranda(47,18,3.54,3.7,9)
for i in [-2,-1,0,1,2]:
    part('Dormer','ivory',(i*8,9.23,5.7),(3.25,1.16,4.1))
    hip(i*8,5.7,3.6,4.35,9.85,.89)
    face('glass',i*8,7.8,8.85,2.47,.84)
part('Lantern','walnut',(10,12,0),(6,2.7,6))
hip(10,0,7,7,13.4,2.36,cut=.48)
face('light',10,3.03,12.27,4.9,.65)
part('Flagstaff','steel',(10,16.41,0),(.09,1.9,.09))
begin('Hotel',190)
block(46,15,-1,9.6,'stone')
hip(0,0,47,16,9.65,3.6)
for y in [.6,3.8,7]:
    glass(46,15,y,1.9,13,False)
    face('ivory',0,7.58,y-.15,46,.18)
for i in range(7):
    part('Skylight','glass',((i-3)*5.7,11.58,4),(2,.18,2),angle=-.42)
begin('Weiherhof',280)
block(49,22,-1,5.2,'walnut')
hip(0,0,50.7,24,5.25,4.4,'slate',.06)
glass(49,22,.55,3.35,12)
veranda(48,22,4.6,3,9,'slate')
for i in range(5):
    x=9.6*(i-2)
    face('ivory',x,11.1,.22,8,.85)
    part('Planter','walnut',(x,.51,14.1),(5,.94,.54))
    part('Box hedge','pine',(x,1.15,14.1),(4.97,.45,.56))
begin('Trier',340)
block(24,16,-1,4.5)
hip(0,0,25.4,17.4,4.54,2.6,'steel',.26)
glass(24,16,.47,3.27,7)
veranda(23,16,3.95,4,6)
for i in [-1,0,1]:
    part('Parasol stem','steel',(i*7,1.47,13.8),(.09,2.98,.09))
    hip(i*7,13.8,4.35,4.35,2.85,.76,'ivory',.49)
    part('Terrace table','walnut',(i*7,.82,13.8),(1.6,.15,1.6))
begin('PracticeLine',390)
block(38,6,-1,3.32,'slate')
hip(0,0,39.4,7.7,3.4,1.27,'walnut')
for i in range(10):
    x=3.8*(i-4.5)
    face('rubber',x,3.04,.01,3.45,3.03)
    face('turf',x,3.09,.12,3,.29)
    face('ivory',x-1.81,3.11,.02,.15,3.1)
    face('bronze',x,3.11,2.79,1.2,.18)
part('Range canopy','walnut',(0,3.15,3.72),(39,.18,2))
begin('Lodge',460)
block(30,17,-1,4.25,'stone')
hip(0,0,31.25,18.3,4.32,2.86)
glass(30,17,.6,2.44,8,False)
face('walnut',0,8.59,.04,5.4,3.73)
face('slate',0,8.61,.14,4.89,3.48)
part('Entry','slate',(0,3.87,9.25),(6.1,.22,2.1))

Path('character-build').mkdir(exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path('character-build/Venues.blend').resolve()),compress=True)
(out/'venue-models.js').write_text('globalThis.RangeVenues='+json.dumps(dict(colors=colors,models=models),separators=(',',':'))+';\n')
print({k:sum(len(t) for c,p,t in v['mesh']) for k,v in models.items()})
