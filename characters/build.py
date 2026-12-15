"""Generate editable, segmented character meshes in Blender. Units are metres.
blender -b --factory-startup --python-exit-code 1 -P tools/characters/build.py
The game exports Blender triangles in a Y-up coordinate system with semantic
material IDs. Joint-local limbs are posed by the replay clock on Android.
"""
import bpy, json, math
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent if HERE.parent.name=='tools' else HERE.parent
A=ROOT/'app/src/main/assets'
A.mkdir(parents=True,exist_ok=True)
out=ROOT/'character-build'
out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
palette={
 'polo':'147776','skin':'b6744e','pants':'293b4d','white':'f9f8ee','leather':'372621',
 'sole':'202b31','eye':'271e1d','hair':'43332c','mouth':'7e433d','metal':'acb7bd',
 'bag':'19334a','gold':'ffc36e','cap':'f3efe3','bib':'e6f4eb','trim':'154844',
 'shade':'162a3b','ticket':'a2da90','seam':'bfd0cd'}
materials={}
for tag,value in palette.items():
    m=bpy.data.materials.new(tag)
    m.diffuse_color=tuple((c/255)**2.2 for c in bytes.fromhex(value))+(1,)
    m.use_nodes=True
    shader=m.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=m.diffuse_color
    shader.inputs['Roughness'].default_value=.38 if tag in ('metal','shade') else .74
    materials[tag]=m

def xyz(q):return Vector((q[0],-q[2],q[1]))
def new(name,tag,verts,faces,bone='root'):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([xyz(v) for v in verts],[],faces)
    mesh.validate()
    mesh.update()
    mesh.materials.append(materials[tag])
    for f in mesh.polygons:f.use_smooth=True
    obj=bpy.data.objects.new(name,mesh)
    coll.objects.link(obj)
    obj['joint']=bone
    obj['fabric']=tag
    obj.location.x=offset
    if bone in joints:
        a,b=map(xyz,joints[bone])
        obj.location+=a
        obj.rotation_mode='QUATERNION'
        obj.rotation_quaternion=(b-a).to_track_quat('Z','Y')
        obj.scale.z=(b-a).length
    return obj

def loft(name,tag,rows,n=10,bone='root'):
    vs=[];fs=[]
    for j,(y,rx,rz,x,z) in enumerate(rows):
        for i in range(n):
            t=2*pi*i/n
            vs.append((x+rx*cos(t),y,z+rz*sin(t)))
            if j:
                a=(j-1)*n+i;b=(j-1)*n+(i+1)%n
                fs.append((a,a+n,b+n,b))
    fs.append(tuple(range(n)))
    fs.append(tuple(range(len(vs)-1,len(vs)-n-1,-1)))
    new(name,tag,vs,fs,bone)

def oval(name,tag,p,r,n=8,bone='root'):
    x,y,z=p;w,h,d=r
    loft(name,tag,[(y+h*t,w*f,d*f,x,z) for t,f in ((-.95,.36),(-.32,.96),(.33,.96),(.95,.36))],n,bone)
def box(name,tag,x,y,z,w,h,d,bone='root'):
    loft(name,tag,[(y-h,w,d,x,z),(y+h,w,d,x,z)],4,bone)
def profile(name,tag,rows,n=10,bone='body'):
    loft(name,tag,[(y,x,z,0,c) for y,x,z,c in rows],n,bone)
def bar(name,tag,a,b,r,n=6):
    v=(xyz(b)-xyz(a)).normalized()
    u=v.orthogonal().normalized();w=v.cross(u)
    points=[]
    for p in (a,b):
        for k in range(n):
            q=xyz(p)+r*(u*cos(2*pi*k/n)+w*sin(2*pi*k/n))
            points.append((q.x,q.z,-q.y))
    new(name,tag,points,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])


def portrait(pro):
    # Licensed hm08 face mesh. Use the actual jaw, nose, ears and brow topology
    # and remove the torso below the neckline before reducing for mobile.
    folder=Path(__file__).parent
    vs=[];faces=[];group=''
    for line in (folder/'base.obj').read_text().splitlines():
        bits=line.split()
        if not bits:continue
        if bits[0]=='v':vs.append(Vector(tuple(map(float,bits[1:4]))))
        if bits[0]=='g':group=bits[1]
        if bits[0]=='f' and group=='body':
            faces.append([int(token.split('/')[0])-1 for token in bits[1:]])
    shape='caucasian-male-young.target' if pro else 'caucasian-female-young.target'
    for line in (folder/shape).read_text().splitlines():
        v=line.split()
        if v and v[0].isdigit():vs[int(v[0])]+=Vector(tuple(map(float,v[1:4])))
    ey=8.216 if pro else 6.795
    ez=1.304 if pro else 1.115
    keep=[f for f in faces if all(vs[i].y>ey-1.42 and abs(vs[i].x)<1.02 and vs[i].y<ey+.67 for i in f)]
    ids=sorted({i for f in keep for i in f})
    remap={i:j for j,i in enumerate(ids)}
    points=[(vs[i].x*.107,1.595+(vs[i].y-ey)*.105,.085+(vs[i].z-ez)*.106) for i in ids]
    # Tuck the cut perimeter of the scan inside the moving neck.
    def taper(x,y,z):
        f=min(1,max(0,(1.493-y)/.038))
        r=math.hypot(x,z-.012)
        k=1-f*max(0,1-.039/max(.001,r))
        return x*k,y,.012+(z-.012)*k
    points=[taper(*p) for p in points]
    obj=new('Anatomical portrait','skin',points,[[remap[i] for i in f] for f in keep],'face')
    mod=obj.modifiers.new('Mobile topology','DECIMATE')
    obj.data.calc_loop_triangles()
    mod.ratio=min(1,(8200 if pro and closeup else 2450 if pro else 1350)/len(obj.data.loop_triangles))
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    for side in (-1,1):
        x=side*.032
        oval('Sclera','white',(x,1.595,.085),(.0138,.012,.014),10,'face')
        oval('Iris','eye',(x,1.59,.098),(.0054,.0056,.0019),8,'face')
        oval('Brow','hair',(x,1.611,.101),(.021,.003,.003),10,'face')
        oval('Sideburn','hair',(side*.076,1.611,.04),(.005,.024,.021),8,'face')
    oval('Lips','mouth',(0,1.517,.117),(.023,.003,.002),10,'face')
    profile('Short hair','hair',[(1.513,.051,.041,-.028),(1.57,.075,.061,-.018),(1.622,.084,.085,-.002),(1.674,.084,.097,.012)],14,'face')
    if not pro:oval('Tied hair','hair',(0,1.526,-.088),(.047,.105,.035),10,'face')
    # Six-panel cap with a curved bill.
    profile('Fitted cap','cap',[(1.631,.091,.111,.011),(1.66,.094,.116,.012),(1.699,.087,.107,.008),(1.728,.065,.078,.007),(1.743,.03,.044,.007)],18,'face')
    profile('Band','trim',[(1.63,.092,.113,.011),(1.64,.094,.115,.011)],18,'face')
    pts=[];fs=[]
    for j in range(13):
        t=(j-6)/6
        for z in [0,.084]:
            pts.append((.087*t,1.641-.024*t*t-z*.14,.087+z*(1-.31*t*t)))
        if j:fs.append((j*2-2,j*2-1,j*2+1,j*2))
    new('Curved bill','cap',pts,fs,'face')
    box('Embroidered badge','trim',0,1.678,.125,.015,.013,.004,'face')
    if not pro:
        for i in (-1,1):
            oval('Shades','shade',(i*.037,1.589,.116),(.038,.021,.009),10,'face')
        box('Bridge','metal',0,1.596,.12,.016,.003,.003,'face')

def shirt():
    # A shared edge loop around each armhole joins sleeve, shoulder and torso.
    rows=[(.938,.155,.112),(.972,.171,.12),(1.013,.181,.126),
          (1.07,.166,.122),(1.142,.177,.121),(1.20,.196,.134),
          (1.245,.203,.138),(1.29,.21,.139),(1.33,.217,.132),
          (1.373,.218,.115),(1.402,.191,.092),(1.423,.124,.083),(1.434,.075,.069)]
    N=32
    vs=[];fs=[];blend=[]
    for j,(y,w,d) in enumerate(rows):
        for i in range(N):
            a=2*pi*i/N
            x=w*cos(a)
            ripple=.0035*sin(9*a+15*y)+.002*math.cos(17*a+29*y)
            bust=.013*max(0,sin(a))**2*math.exp(-((y-1.29)/.085)**2)
            vs.append((x,y,(d+ripple)*sin(a)+bust))
            blend.append(0)
            if j and not (7<=j<=10 and (i+3)%16<6):
                u=(j-1)*N+i;v=(j-1)*N+(i+1)%N
                fs.append((u,u+N,v+N,v))
    for side in (-1,1):
        center=0 if side==1 else 16
        def at(j,i):return j*N+(center+side*i)%N
        seam=([at(6,i) for i in range(-3,3)]+[at(j,3) for j in range(6,10)]+
              [at(10,i) for i in range(3,-3,-1)]+[at(j,-3) for j in range(10,6,-1)])
        for y,c,w,d,weight in [(1.346,.222,.064,.082,.38),(1.303,.232,.073,.085,.7),
              (1.257,.226,.076,.084,.94),(1.211,.218,.073,.078,1),
              (1.176,.208,.072,.076,1),(1.165,.206,.071,.075,1),(1.16,.205,.068,.071,1)]:
            nxt=[]
            for i in range(20):
                a=pi-(i-3)*pi/10
                nxt.append(len(vs))
                vs.append((side*(c+w*cos(a)),y+(.062 if weight<.5 else .026 if weight<.9 else .005)*cos(a),d*sin(a)))
                blend.append(side*weight)
            for i in range(20):
                face=(seam[i-1],seam[i],nxt[i],nxt[i-1])
                fs.append(face if side==-1 else face[::-1])
            seam=nxt
    obj=new('Performance shirt','polo',vs,fs,'body')
    for s in (-1,1):
        group=obj.vertex_groups.new(name='sleeve'+str(s))
        for i,w in enumerate(blend):group.add([i],max(0,w*s),'REPLACE')
    mod=obj.modifiers.new('Shoulder continuity','SUBSURF')
    mod.levels=1
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    for v in obj.data.vertices:
        x,d,y=v.co
        f=math.exp(-((y-1.035)/.084)**2)
        v.co.y+=f*(.005*sin(142*y+18*x+1.5*sin(24*x))+.002*cos(264*y-40*x))
    obj.data.update()


def body(role):
    pro=role=='Golfer';bag=role=='Caddie';fan=role=='Spectator'
    N=6 if fan else 25 if closeup else 16 if pro else 12
    for side in (-1,1):
        k=str(side)
        u=side*(.222 if pro else .117)
        knee=(side*(.185 if pro else .115),.48,.06 if pro else .018)
        joints['leg'+k]=((side*.093,.90,0),knee)
        joints['calf'+k]=(knee,(u,.092,0))
        shoulder=(side*.203,1.34,0)
        elbow=(side*(.174 if pro else .252),1.04,.17 if pro else .03)
        hand=(side*(.018 if pro else .25),.8,.36 if pro else .09)
        joints['upper'+k]=(shoulder,elbow)
        joints['lower'+k]=(elbow,hand)
        def limb(part,tag,rows):
            if closeup:
                # Each sleeve-to-wrist and hip-to-ankle strip is a single
                # continuous surface. Bind the second half to the next joint.
                if part=='calf' or (part=='lower' and rows[0][0]<0):return
                if part=='leg':
                    rows=rows[:-1]+[(1,.074,.078),(1.095,.071,.074),(1.30,.073,.075),
                         (1.68,.056,.063),(1.89,.058,.068),(1.96,.063,.071),(2,.06,.065)]
                if part=='upper' and tag in ('polo','trim'):return
                if part=='upper' and tag=='skin':
                    rows=[(.38,.063,.064),(.67,.058,.061),(.91,.049,.049),(1,.049,.047),
                          (1.10,.05,.05),(1.29,.055,.05),(1.75,.035,.038),(1.951,.031,.034)]
            loft(part+k,tag,[(v,w,d,0,0) for v,w,d in rows],N,part+k)
        limb('leg','pants',[(-.10,.091,.105),(.22,.101,.11),(.63,.082,.086),(.91,.071,.074),(1.045,.069,.076)])
        limb('calf','pants' if not fan else 'skin',[(-.05,.072,.075),(.30,.073,.075),(.68,.056,.063),(.89,.058,.068),(.96,.063,.071),(1,.06,.065)])
        loft('Shoe'+k,'white',[(.02,.068,.142,u,.044),(.07,.071,.135,u,.041),(.128,.061,.079,u,-.008)],N,'foot'+k)
        loft('Outsole'+k,'sole',[(.001,.068,.14,u,.044),(.025,.071,.143,u,.044)],N,'foot'+k)
        if not fan:
            loft('Heel counter','trim',[(.024,.068,.061,u,-.042),(.081,.068,.048,u,-.045),(.10,.059,.044,u,-.041)],12,'foot'+k)
            loft('Sock','white',[(.098,.054,.053,u,0),(.15,.051,.048,u,0)],10,'foot'+k)
            for j in range(3):box('Laces','seam',u,.104-j*.009,.046+j*.021,.048,.004,.01,'foot'+k)
        limb('upper','polo',[(-.13,.052,.07),(.14,.08,.083),(.56,.069,.073)])
        limb('upper','trim',[(.52,.071,.074),(.578,.069,.074)])
        limb('upper','skin',[(.54,.058,.06),(1.07,.046,.048)])
        limb('lower','skin',[(-.07,.048,.046),(.29,.055,.05),(.89,.031,.034)])
        glove='white' if pro and side<0 else 'skin'
        if closeup:
            # Finger arcs curl around the common grip axis in hand-local space.
            palm='grip'+k
            profile('Metacarpals',glove,[(-.043,.022,.018,.024),(-.032,.03,.021,.022),
                (.002,.034,.023,.024),(.032,.026,.018,.022)],12,palm)
            for finger in range(4):
                y=(finger-1.5)*.017
                pts=[];fs=[]
                for j in range(9):
                    a=-.32+j*.53
                    radius=.0094-.002*(j/8)**4
                    for i in range(8):
                        t=i*pi/4;r=.021+radius*cos(t)
                        pts.append((side*r*cos(a),y+radius*sin(t),r*sin(a)))
                        if j:
                            u=(j-1)*8+i;v=(j-1)*8+(i+1)%8
                            fs.append((u,u+8,v+8,v))
                fs.append(tuple(range(64,72)))
                new('Curled digit',glove,pts,fs,palm)
            oval('Opposing digit',glove,(-side*.019,.022,.016),(.013,.029,.012),10,palm)
            continue
        if fan:
            limb('lower','skin',[(.84,.035,.035),(1.01,.044,.04),(1.16,.037,.036),(1.21,.021,.022)])
        else:
            limb('lower',glove,[(.84,.031,.033),(.92,.032,.032),(1,.043,.027),(1.095,.035,.025)])
            if pro and side<0:
                limb('lower','seam',[(.84,.032,.034),(.872,.033,.034)])
                box('Glove tab','trim',.024,.88,0,.013,.032,.014,'lower'+k)
            for i in range(4):
                x=(i-1.5)*.016
                loft('Finger',glove,[(1.05,.011,.014,x,.004),(1.133,.01,.014,x,.016),
                    (1.14 if pro else 1.26,.008,.011,x,.039 if pro else .017)],6,'lower'+k)
            oval('Thumb',glove,(-side*.03,1.009,.022),(.014,.093,.017),7,'lower'+k)

    profile('Seat','pants',[(.79,.139,.105,0),(.86,.179,.126,0),(.954,.158,.115,0)],N,'root')
    profile('Belt','leather',[(.919,.167,.121,0),(.956,.162,.12,0)],N,'root')
    box('Buckle','metal',0,.937,.122,.042,.018,.009)
    if closeup:shirt()
    elif not bag:profile('Tailored polo','polo',[(.94,.16,.12,0),(.99,.171,.132,.003),(1.11,.16,.124,0),(1.26,.205,.135,.006),(1.35,.227,.122,0),(1.39,.18,.10,0),(1.435,.079,.075,0)],N)
    profile('Neck','skin',[(1.39,.07,.07,0),(1.532,.056,.063,.01)],N)
    profile('Collar','trim',[(1.389,.106,.096,0),(1.442,.077,.074,0)],N)
    if pro:
        box('Placket','trim',0,1.342,.131,.013,.047,.01,'body')
        for j in range(2):box('Button','white',0,1.356-j*.029,.136+j*.011,.004,.004,.004,'body')
    if pro:
        for side in (-1,1):
            new('Folded collar','trim',[(.015*side,1.397,.103),(.077*side,1.443,.019),(.125*side,1.386,.079),(.07*side,1.338,.128)],[(0,1,2),(2,3,0)],'body')
            box('Belt keeper','pants',side*.113,.935,.094,.012,.032,.012)
        for y,rx,rz in [] if closeup else [(1.26,.207,.138),(1.28,.211,.136),(1.30,.216,.134)]:
            profile('Piqué stripe','trim',[(y,rx,rz,.006),(y+.006,rx+.001,rz,.006)],16)
        oval('Shirt crest','white',(-.089,1.33,.13),(.014,.012,.004),8,'body')
    if bag:
        profile('Course bib','bib',[(.942,.165,.128,0),(.99,.18,.141,.003),(1.15,.184,.146,.003),(1.28,.215,.149,.003),(1.345,.224,.128,0),(1.39,.18,.103,0),(1.425,.083,.074,0)],16)
        profile('Bib band','trim',[(1.225,.211,.152,.003),(1.27,.222,.154,.003)],16)
    if not fan:portrait(pro)
    else:
        face='face'
        profile('Jaw and temples','skin',[(1.467,.037,.049,.052),(1.504,.078,.084,.031),(1.566,.098,.101,.018),(1.645,.1,.103,.015),(1.707,.082,.08,.012),(1.731,.041,.045,.009)],N,face)
        profile('Hair','hair',[(1.573,.098,.074,-.021),(1.642,.104,.099,.009),(1.711,.091,.089,.009),(1.746,.038,.045,.006)],N,face)
        oval('Nose','skin',(0,1.562,.118),(.016,.03,.021),6,face)
        for side in (-1,1):
            if not fan:oval('Ear','skin',(side*.098,1.563,.009),(.014,.031,.022),6,face)
            box('Eye','eye',side*.039,1.589,.113,.013,.005,.006,face)
            if not fan:box('Brow','hair',side*.04,1.604,.112,.027,.005,.006,face)
        box('Lip','mouth',0,1.527,.115,.023,.004,.006,face)
        if not pro:box('Sport shades','shade',0,1.59,.115,.105,.032,.018,face)
        profile('Crown','cap',[(1.636,.112,.117,.012),(1.689,.11,.112,.009),(1.732,.08,.083,.01),(1.746,.037,.041,.01)],N,face)
        profile('Visor','cap',[(1.626,.097,.083,.117),(1.64,.103,.086,.117)],N,face)
        box('Cap badge','trim',0,1.675,.127,.022,.012,.005,face)
        if pro:
            oval('Ponytail','hair',(0,1.538,-.118),(.046,.108,.043),8,'tail')
    if fan:
        for side in (-1,1):
            box('Lanyard','white',side*.027,1.31,.142,.006,.098,.004,'body')
        box('Pass','ticket',0,1.204,.152,.042,.055,.004,'body')
    if bag:
        loft('Carry bag','bag',[(.32,.11,.11,.31,-.112),(.42,.14,.152,.30,-.14),(.95,.134,.142,.25,-.256),(1.14,.16,.165,.239,-.302)],12)
        for h in (.40,.9,1.13):
            loft('Piping','gold',[(h,.158,.166,.34-.09*h,-.05-.22*h),(h+.027,.158,.166,.34-.09*h,-.05-.22*h)],10)
        oval('Pocket','trim',(.405,.65,-.157),(.079,.213,.118))
        bar('Carry strap','leather',(.14,1.4,.046),(.30,.54,-.068),.027)
        bar('Shoulder','leather',(.14,1.4,.046),(.24,1.1,-.28),.026)
        for j in range(7):
            x=.14+(j%4)*.06;z=-.35+.105*(j//4)
            end=(x,1.32+(j%3)*.07,z)
            bar('Club','metal',(x,1.1,z+.02),end,.008)
            oval('Headcover','white' if j%2 else 'gold',end,(.034,.046,.032),6)

def refine():
    # Keep hard edges on the visor, soles, stitching and hardware. Round the
    # large volumes and shape small tension folds within the garment surface.
    for obj in list(coll.objects):
        if not obj.name.startswith(('leg','calf','upper','lower','Shoe','Tailored polo','Neck','Seat','Fitted cap','Finger','Thumb','Short hair','Collar','Outsole','Heel counter')):
            continue
        mod=obj.modifiers.new('Close-up tailoring','SUBSURF')
        mod.levels=1
        mod.render_levels=1
        bpy.context.view_layer.objects.active=obj
        bpy.ops.object.modifier_apply(modifier=mod.name)
        for vert in obj.data.vertices:
            x,y,z=vert.co
            if obj.name.startswith('Tailored polo'):
                strength=.004*math.exp(-((z-1.026)/.079)**2)
                vert.co.y+=strength*sin(143*z+13*x+5*sin(9*x))
            elif obj.name.startswith(('leg','calf')):
                f=abs(z-1)
                vert.co.y+=.0032*sin(54*f+38*x)*math.exp(-((f-.13)/.16)**2)
        obj.data.update()
        if obj.name.startswith('leg') or (obj.name.startswith('upper') and obj['fabric']=='skin'):
            first=obj['joint']
            second=first.replace('leg','calf').replace('upper','lower')
            a=obj.vertex_groups.new(name=first)
            b=obj.vertex_groups.new(name=second)
            for v in obj.data.vertices:
                f=min(1,max(0,(v.co.z-.77)/.46))
                w=f*f*(3-2*f)
                a.add([v.index],1-w,'REPLACE')
                b.add([v.index],w,'REPLACE')
            # Keep the rigged bind strip in a straight rest pose in Blender.
            u,d=joints[first]
            tip=joints[second][1]
            axis=xyz(tip)-xyz(u)
            obj.rotation_quaternion=axis.to_track_quat('Z','Y')
            obj.scale.z=axis.length/2

def bake():
    # Offline tangent normals, roughness and albedo modulation. Two tiled
    # channels per surface are packed into a 256-square four-material atlas.
    import numpy as np,base64
    rng=np.random.default_rng(64)
    y,x=np.mgrid[:128,:128]
    atlas=np.empty((256,256,4),dtype=np.uint8)
    for i,rough in enumerate((.52,.83,.76,.39)):
        grain=rng.standard_normal(x.shape)
        pores=sum(np.roll(grain,j,axis=k) for j in (-1,1) for k in (0,1))*.25
        if i==0:h=.085*pores+.034*grain
        if i==1:h=.13*np.sin(x*pi/2)*np.cos(y*pi/3.2)+.045*grain
        if i==2:h=.082*np.sin((x+y)*pi/2)+.04*pores
        if i==3:h=.052*pores+.035*grain
        du,dv=[np.roll(h,1,k)-np.roll(h,-1,k) for k in (1,0)]
        length=np.sqrt(1+du*du+dv*dv)
        packed=np.stack([.5+.5*du/length,.5+.5*dv/length,rough+.045*pores,.94+h*.38],axis=-1)
        a,b=i//2*128,i%2*128
        atlas[a:a+128,b:b+128]=np.rint(np.clip(packed,0,1)*255)
    return base64.b64encode(atlas.tobytes()).decode('ascii')


def export():
    result={}
    for i,role in enumerate(['Golfer','Caddie','Spectator','GolferHigh']):
        global offset,coll,joints,closeup
        closeup=role=='GolferHigh'
        offset=(i-1)*1.6
        coll=bpy.data.collections.new(role)
        scene.collection.children.link(coll)
        joints={}
        body('Golfer' if closeup else role)
        if closeup:refine()
        data=[]
        for obj in coll.objects:
            mesh=obj.data
            mesh.calc_loop_triangles()
            points=[[round(v.co.x*1000),round(v.co.z*1000),round(-v.co.y*1000)] for v in mesh.vertices]
            record=[obj['joint'],obj['fabric'],points,[list(t.vertices) for t in mesh.loop_triangles]]
            if obj.name.startswith('Performance shirt'):
                l,r=obj.vertex_groups
                record.append(['sleeves',[round((sum(g.weight*(1 if g.group==1 else -1) for g in v.groups))*255) for v in mesh.vertices]])
            elif obj.vertex_groups:
                child=obj.vertex_groups[1]
                record.append([child.name,[round(child.weight(v.index)*255) for v in mesh.vertices]])
            data.append(record)
        result[role]=data
        print(role,sum(len(t[3]) for t in data),'triangles')
    (A/'players-blender.js').write_text('globalThis.RangeCast='+json.dumps(dict(colors=palette,models=result,atlas=bake()),separators=(',',':'))+';\n')
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Private-Range.blend'),compress=True)
export()
