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
    if not closeup:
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
        if not closeup:oval('Sideburn','hair',(side*.076,1.611,.04),(.005,.024,.021),8,'face')
    if not closeup:oval('Lips','mouth',(0,1.517,.117),(.023,.003,.002),10,'face')
    if not closeup:profile('Short hair','hair',[(1.513,.051,.041,-.028),(1.57,.075,.061,-.018),(1.622,.084,.085,-.002),(1.674,.084,.097,.012)],14,'face')
    if not pro:oval('Tied hair','hair',(0,1.526,-.088),(.047,.105,.035),10,'face')
    # Six-panel cap with a curved bill.
    profile('Fitted cap','cap',[(1.631,.091,.111,.011),(1.66,.094,.116,.012),(1.699,.087,.107,.008),(1.728,.065,.078,.007),(1.743,.03,.044,.007)],18,'face')
    if closeup:profile('Hat liner','cap',[(1.629,.091,.111,.011),(1.646,.093,.114,.011),(1.657,.09,.111,.011)],32,'face')
    profile('Band','trim',[(1.63,.092,.113,.011),(1.64,.094,.115,.011)],18,'face')
    pts=[];fs=[]
    for j in range(13):
        t=(j-6)/6
        for z in [0,.084]:
            pts.append((.087*t,1.641-.024*t*t-z*.14,.087+z*(1-.31*t*t)))
        if j:fs.append((j*2-2,j*2-1,j*2+1,j*2))
    new('Curved bill','cap',pts,fs,'face')
    if closeup:
        # Keep the visor joined to the curved crown at the temples.
        bill=next(o for o in coll.objects if o.name.startswith('Curved bill'))
        for v in bill.data.vertices:
            if v.co.y>-.09:
                v.co.y=-.095+.071*(v.co.x/.087)**2
                v.co.z=1.644
        mod=bill.modifiers.new('Stitched edge','SOLIDIFY')
        mod.thickness=.003
        bpy.context.view_layer.objects.active=bill
        bpy.ops.object.modifier_apply(modifier=mod.name)
        oval('Crown button','cap',(0,1.743,.006),(.009,.005,.009),8,'face')
        for side in (-1,1):
            # A continuous tapered hairline at the temples and nape.
            pts=[];fs=[]
            for j in range(21):
                a=.94+j*(pi-.94)/20
                low=1.594-.06*clamp((a-1.56)/1.45)+.002*cos(5*j)
                for h,rx,rz in [(low,.078,.09),(low+.021,.084,.109),(1.647,.086,.111)]:
                    pts.append((side*rx*sin(a),h,.008+rz*cos(a)))
                if j:
                    i=3*j
                    for k in (0,1):fs.append((i+k-3,i+k-2,i+k+1,i+k))
            new('Temple and nape','hair',pts,fs,'face')
            for j in range(2):
                oval('Cap eyelet','trim',(side*(.067+.018*j),1.682,.083-.038*j),(.003,.003,.003),6,'face')
        for j in range(2):
            # Two narrow embroidered chevrons, no sponsor mark.
            h=1.674+.008*j
            new('Peak stitching','white',[(-.012,h-.006,.123),(0,h+.004,.122),(.012,h-.006,.123),(.012,h-.002,.122),(0,h+.008,.121),(-.012,h-.002,.122)],[(0,1,4,5),(1,2,3,4)],'face')
    else:box('Embroidered badge','trim',0,1.678,.125,.015,.013,.004,'face')
    if not pro:
        for i in (-1,1):
            oval('Shades','shade',(i*.037,1.589,.116),(.038,.021,.009),10,'face')
        box('Bridge','metal',0,1.596,.12,.016,.003,.003,'face')

def read_obj(file,body=False):
    vs=[];tex=[];fs=[];group=''
    for line in (HERE/file).read_text().splitlines():
        t=line.split()
        if not t:continue
        if t[0]=='v':vs.append(Vector(tuple(map(float,t[1:4]))))
        if t[0]=='vt':tex.append(tuple(map(float,t[1:3])))
        if t[0]=='g':group=t[1]
        if t[0]=='f' and (not body or group=='body'):
            fs.append([tuple(int(z)-1 for z in a.split('/')[:2]) for a in t[1:]])
    if body:
        for line in (HERE/'caucasian-male-young.target').read_text().splitlines():
            t=line.split()
            if t and t[0].isdigit():vs[int(t[0])]+=Vector(tuple(map(float,t[1:4])))
    return vs,tex,fs

def fit(name,tag,bone,src,tile,transform,budget=0):
    # Preserve the artist's UVs through topology reduction. Hidden geometry
    # inside garments is omitted before creating any Blender objects.
    vs,tex,fs=src
    coords=[transform(v) for v in vs]
    faces=[f for f in fs if all(coords[i] is not None for i,j in f)]
    ids=sorted({i for f in faces for i,j in f})
    index={i:j for j,i in enumerate(ids)}
    obj=new(name,tag,[coords[i] for i in ids],[[index[i] for i,j in f] for f in faces],bone)
    mesh=obj.data
    layer=mesh.uv_layers.new(name='Tour')
    for poly,f in zip(mesh.polygons,faces):
        for k,(_,j) in zip(poly.loop_indices,f):
            u,v=tex[j]
            layer.data[k].uv=((tile%2+u)*.5,(tile//2+v)*.5)
    if budget:
        mesh.calc_loop_triangles()
        if len(mesh.loop_triangles)>budget:
            m=obj.modifiers.new('Mobile topology','DECIMATE')
            m.ratio=budget/len(mesh.loop_triangles)
            bpy.context.view_layer.objects.active=obj
            bpy.ops.object.modifier_apply(modifier=m.name)
    return obj

def clamp(x):return min(1,max(0,x))
def high_player():
    human=read_obj('base.obj',True)
    def face(v):
        x,y,z=v
        # One continuous surface from the collar through the jaw.
        if abs(x)>1.17 or y<5.84 or y>8.59:return
        x*=.105;y=1.596+(y-8.216)*.105;z=.085+(z-1.304)*.106
        base=clamp((1.512-y)/.07)
        z+=.024*base
        # Round the lower cross-section and flare gently into the collar.
        weight=base*base*(3-2*base)
        r=max(.001,math.hypot(x,z))
        collar=clamp((1.454-y)/.073)
        width=.044+collar*.026
        depth=.046+collar*.015
        return x*(1-weight+weight*width/r),y-clamp((1.463-y)/.022)*max(0,r-.069)*.82,z*(1-weight+weight*depth/r)+.007*weight
    head=fit('Portrait','skin','face',human,0,face,8670)
    # Pin the neckline to the shoulder frame. The chin follows the face.
    skull=head.vertex_groups.new(name='face')
    base=head.vertex_groups.new(name='neckBase')
    for v in head.data.vertices:
        f=clamp((1.518-v.co.z-max(0,-v.co.y-.032)*.82)/.116)
        w=f*f*(3-2*f)
        skull.add([v.index],1-w,'REPLACE')
        base.add([v.index],w,'REPLACE')
    shoes=read_obj('shoes05.obj')
    for side in (-1,1):
        key=str(side)
        # Straighten each arm around the hm08 shoulder, elbow and wrist
        # landmarks before binding the swing skeleton.
        a=Vector((side*1.88,5.82,.21));b=Vector((side*3.55,3.90,.19));c=Vector((side*4.88,2.63,2.07))
        up=(b-a).normalized();down=(c-b).normalized()
        bisector=(up+down).normalized()
        across=up.cross(Vector((0,0,1))).normalized()
        def arm(v):
            d=v-b
            lower=d.dot(bisector)>0
            axis=down if lower else up
            f=d.dot(bisector)/axis.dot(bisector)
            t=1+f/((c-b).length if lower else (b-a).length)
            if t<.24 or t>1.99:return
            radial=d-axis*f
            if radial.length>.83:return
            lateral=up.rotation_difference(down)@across if lower else across
            return radial.dot(lateral)*.091,t,radial.dot(lateral.cross(axis))*.091
        obj=fit('Anatomical arm '+key,'skin','upper'+key,human,0,arm)
        bind(obj)
        if side<0:
            profile('Glove cuff','white',[(.835,.035,.034,0),(.88,.036,.035,0),(.954,.034,.033,0)],16,'lower-1')
            profile('Glove piping','trim',[(.84,.036,.035,0),(.86,.036,.035,0)],16,'lower-1')
            box('Closure','leather',.03,.907,.003,.006,.05,.024,'lower-1')
        def shoe(v):
            x,y,z=v
            if x*side<0:return
            return side*.222+(x-side*1.99)*.106,(y+8.3474)*.105,(z-.27)*.1
        fit('Tour trainer '+key,'white','foot'+key,shoes,3,shoe)
    def trousers(v):
        x,y,z=v
        if y>1.9 or abs(x)>2.8:return
        # Straight rest legs, single connected waistband, pivot at each hip.
        h=.104+(y+7.46)*.093
        f=clamp((1.1-y)/8.56)
        return x*.096-math.copysign(.096*f,x),h,(z-.165)*.095
    fit('Tailored slacks','pants','slacks',read_obj('male_casualsuit01.obj'),2,trousers,7800)
    tailoring=[]
    def shirt(v):
        x,y,z=v;side=1 if x>0 else -1
        # Bring the A-pose sleeve toward the relaxed upper arm.
        f=clamp((abs(x)-1.77)/.44)*clamp((6.23-y)/1.26)
        f=f*f*(3-2*f)
        tailoring.append(side*f)
        u=abs(x)-1.88;d=y-5.67
        ang=-.62*f
        xx=1.86+u*cos(ang)-d*sin(ang)
        yy=5.67+u*sin(ang)+d*cos(ang)
        h=.923+(yy-.635)*.086+.012*f
        tuck=clamp((h-.95)/.09)
        return side*xx*.101*(.84+.16*tuck),h,(z-.185+.09*f)*.101*(.8+.2*tuck)
    top=fit('Performance shirt','polo','body',read_obj('Polo_t-shirt.obj'),1,shirt)
    for side in (-1,1):
        group=top.vertex_groups.new(name='sleeve'+str(side))
        for v in top.data.vertices:
            f=clamp(tailoring[v.index]*side)
            group.add([v.index],f*f*(3-2*f),'REPLACE')

def bind(obj):
    first=obj['joint']
    second=first.replace('leg','calf').replace('upper','lower')
    a=obj.vertex_groups.new(name=first)
    b=obj.vertex_groups.new(name=second)
    for v in obj.data.vertices:
        f=clamp((v.co.z-.77)/.46)
        w=f*f*(3-2*f)
        a.add([v.index],1-w,'REPLACE')
        b.add([v.index],w,'REPLACE')
    u,d=joints[first]
    axis=xyz(joints[second][1])-xyz(u)
    obj.rotation_quaternion=axis.to_track_quat('Z','Y')
    obj.scale.z=axis.length/2

def export_mesh(obj):
    mesh=obj.data
    mesh.calc_loop_triangles()
    layer=mesh.uv_layers.active
    verts=[];indices=[];uv=[];lookup={};faces=[]
    for tri in mesh.loop_triangles:
        corners=[]
        for li in tri.loops:
            i=mesh.loops[li].vertex_index
            coord=tuple(round(n*65535) for n in layer.data[li].uv) if layer else ()
            if (i,coord) not in lookup:
                lookup[i,coord]=len(verts)
                v=mesh.vertices[i].co
                verts.append([round(v.x*1000),round(v.z*1000),round(-v.y*1000)])
                indices.append(i)
                if layer:uv.append(coord)
            corners.append(lookup[i,coord])
        faces.append(corners)
    weights=None
    if obj.name.startswith('Performance shirt'):
        weights=['sleeves',[round(sum(g.weight*(1 if g.group==1 else -1) for g in mesh.vertices[i].groups)*255) for i in indices]]
    elif obj.vertex_groups:
        child=obj.vertex_groups[1]
        weights=[child.name,[round(child.weight(i)*255) for i in indices]]
    return [obj['joint'],obj['fabric'],verts,faces,weights,uv or None]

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
        if not closeup:
            def limb(part,tag,rows):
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

    if not closeup:profile('Seat','pants',[(.79,.139,.105,0),(.86,.179,.126,0),(.954,.158,.115,0)],N,'root')
    if closeup:profile('Tour belt','leather',[(.914,.173,.132,0),(.92,.175,.133,0),(.952,.172,.131,0),(.957,.171,.129,0)],36,'root')
    else:profile('Belt','leather',[(.919,.167,.121,0),(.956,.162,.12,0)],N,'root')
    box('Buckle','metal',0,.937,.134 if closeup else .122,.034 if closeup else .042,.018,.009)
    if closeup:high_player()
    elif not bag:profile('Tailored polo','polo',[(.94,.16,.12,0),(.99,.171,.132,.003),(1.11,.16,.124,0),(1.26,.205,.135,.006),(1.35,.227,.122,0),(1.39,.18,.10,0),(1.435,.079,.075,0)],N)
    if pro and not closeup:
        profile('Tapered neck','skin',[(1.365,.068,.064,0),(1.41,.054,.052,0),(1.449,.044,.043,.004),(1.472,.036,.034,.005),(1.485,.028,.027,.005)],N)
    elif not closeup:profile('Neck','skin',[(1.39,.07,.07,0),(1.532,.056,.063,.01)],N)
    if not closeup:profile('Collar','trim',[(1.389,.106,.096,0),(1.442,.077,.074,0)],N)
    if pro and not closeup:
        box('Placket','trim',0,1.342,.131,.013,.047,.01,'body')
        for j in range(2):box('Button','white',0,1.356-j*.029,.136+j*.011,.004,.004,.004,'body')
    if pro:
        for side in (-1,1):
            if not closeup:new('Folded collar','trim',[(.015*side,1.397,.103),(.077*side,1.443,.019),(.125*side,1.386,.079),(.07*side,1.338,.128)],[(0,1,2),(2,3,0)],'body')
            box('Belt keeper','pants',side*.113,.935,.094,.012,.032,.012)
        for y,rx,rz in [] if closeup else [(1.26,.207,.138),(1.28,.211,.136),(1.30,.216,.134)]:
            profile('Piqué stripe','trim',[(y,rx,rz,.006),(y+.006,rx+.001,rz,.006)],16)
        if not closeup:oval('Shirt crest','white',(-.089,1.33,.13),(.014,.012,.004),8,'body')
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
        if not obj.name.startswith(('Neck','Fitted cap','Short hair')):
            continue
        mod=obj.modifiers.new('Close-up tailoring','SUBSURF')
        mod.levels=1
        mod.render_levels=1
        bpy.context.view_layer.objects.active=obj
        bpy.ops.object.modifier_apply(modifier=mod.name)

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
        data=[export_mesh(obj) for obj in coll.objects]
        result[role]=data
        print(role,sum(len(t[3]) for t in data),'triangles')
    import base64
    atlas={key:base64.b64encode((HERE/('tour-'+file+'.jpg')).read_bytes()).decode('ascii') for key,file in [('map','color'),('normalMap','normal'),('roughnessMap','rough')]}
    (A/'players-blender.js').write_text('globalThis.RangeCast='+json.dumps(dict(colors=palette,models=result,atlas=atlas),separators=(',',':'))+';\n')
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Private-Range.blend'),compress=True)
export()
