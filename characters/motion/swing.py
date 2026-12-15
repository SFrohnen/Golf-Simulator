"""Bake the actual mobile replay matrices into an editable Blender Action."""
import bpy,json,math
from mathutils import Vector,Matrix
from pathlib import Path
here=Path(__file__).parent
d=json.loads((here/'poses.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.fps=60;s.frame_start=1;s.frame_end=len(d['frames'])
C=Matrix.Rotation(math.pi/2,4,'X')
def xyz(p):return Vector((p[0],-p[2],p[1]))
def triples(arr):return list(zip(*[iter(arr)]*3))
def link(o):s.collection.objects.link(o);return o
def mat(name,c,r=.74):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 sh=m.node_tree.nodes.get('Principled BSDF');sh.inputs['Base Color'].default_value=m.diffuse_color;sh.inputs['Roughness'].default_value=r
 return m
mesh=bpy.data.meshes.new(f"High • {len(d['index'])//3:,} triangles");obj=link(bpy.data.objects.new('Private Range • Iron',mesh))
mesh.from_pydata([xyz(v) for v in triples(d['position'])],[],triples(d['index']));mesh.update()
colors=mesh.color_attributes.new(name='Surface',type='FLOAT_COLOR',domain='POINT')
for v,c in zip(colors.data,triples(d['color'])):v.color=(*c,1)
# Use the actual mobile UVs. Embed the three baked maps for portable playback.
import base64,tempfile
atlas={}
with tempfile.TemporaryDirectory() as folder:
 for key,encoded in d['atlas'].items():
  path=Path(folder)/(key+'.jpg')
  path.write_bytes(base64.b64decode(encoded))
  image=bpy.data.images.load(str(path))
  if key!='map':image.colorspace_settings.name='Non-Color'
  image.pack();atlas[key]=image
uv=mesh.uv_layers.new(name='Tour')
for loop in mesh.loops:
 i=loop.vertex_index*2
 uv.data[loop.index].uv=d['uv'][i:i+2]
tags={};start=0
for count,tag in d['layers']:
 if tag not in tags:
  c=colors.data[mesh.polygons[start].vertices[0]].color
  m=mat(tag,c[:3],.47 if tag=='skin' else .75)
  n=m.node_tree.nodes.new('ShaderNodeVertexColor');n.layer_name='Surface'
  nodes=m.node_tree.nodes;link_nodes=m.node_tree.links.new
  shader=nodes.get('Principled BSDF')
  mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
  normal=nodes.new('ShaderNodeNormalMap')
  link_nodes(n.outputs['Color'],mix.inputs[1]);link_nodes(mix.outputs[0],shader.inputs['Base Color'])
  link_nodes(normal.outputs[0],shader.inputs['Normal'])
  for key,tex in atlas.items():
   im=nodes.new('ShaderNodeTexImage');im.image=tex
   link_nodes(im.outputs['Color'],{'map':mix.inputs[2],'normalMap':normal.inputs['Color'],'roughnessMap':shader.inputs['Roughness']}[key])
  tags[tag]=len(mesh.materials);mesh.materials.append(m)
 for i in range(start,start+count):
  p=mesh.polygons[i];p.material_index=tags[tag];p.use_smooth=True
 start+=count
arm=bpy.data.armatures.new('Simulator joints');rig=link(bpy.data.objects.new('Swing • 60 Hz',arm))
bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
names=[n or 'spine.'+str(i) for i,n in enumerate(d['names'])]
spineStart=next(i for i,n in enumerate(names) if n.startswith("spine."))
for i,n in enumerate(names):
 bone=arm.edit_bones.new(n)
 h=1.47 if n=='face' else .94+(i-spineStart)*.37/6 if n.startswith('spine') else .94 if n=='root' else .36 if n.startswith(('lower','calf')) else .05 if n.startswith('foot') else 0
 bone.head=(0,0,h);bone.tail=(0,0,h+(.30 if n.startswith(("upper","lower","leg","calf")) else .055))
bpy.ops.object.mode_set(mode='OBJECT');arm.display_type='STICK'
groups=[obj.vertex_groups.new(name=n) for n in names]
for j,(idx,w) in enumerate(zip(d['skinIndex'],d['skinWeight'])):
 if w>0:groups[idx].add([j//4],w,'REPLACE')
obj.modifiers.new('Weighted swing','ARMATURE').object=rig
steel=mat('Shaft',(.44,.49,.5),.23);dark=mat('Rubber',(.016,.022,.03));steel.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.82
def cylinder(name,r,h,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=18,radius=r,depth=h)
 o=bpy.context.object;o.name=name;o.rotation_mode='QUATERNION';o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
 return o
shaft=cylinder('Steel',.007,.884,steel);grip=cylinder('Grip',.017,.19,dark);iron=cylinder('Club head',.034,.124,steel);iron.rotation_quaternion=Vector((1,0,0)).to_track_quat('Z','Y')
def record(o,i):
 for k in ('location','rotation_quaternion','scale'):o.keyframe_insert(data_path=k,frame=i)
for i,f in enumerate(d['frames'],1):
 for n,vals in zip(names,f['bones']):
  b=rig.pose.bones[n];rest=b.bone.matrix_local
  M=Matrix([vals[j:j+4] for j in range(0,16,4)]).transposed()
  prev=b.rotation_quaternion.copy()
  b.matrix_basis=rest.inverted()@C@M@C.inverted()@rest
  if b.rotation_quaternion.dot(prev)<0:b.rotation_quaternion.negate()
  record(b,i)
 p=f['pose'];a=xyz(p['grip']);z=xyz(p['head']);axis=z-a
 for o,fraction in [(shaft,.5),(grip,.05)]:
  o.location=a+axis*fraction
  q=axis.to_track_quat('Z','Y')
  if q.dot(o.rotation_quaternion)<0:q.negate()
  o.rotation_quaternion=q;record(o,i)
 iron.location=z;record(iron,i)
rig.animation_data.action.name='Iron swing | Address to finish'
for action in bpy.data.actions:
 for curve in action.fcurves:
  for k in curve.keyframe_points:k.interpolation='LINEAR'
for i,n in [(1,'Address'),(40,'Takeaway'),(56,'Top'),(76,'Impact'),(87,'Release'),(113,'Finish')]:s.timeline_markers.new(n,frame=i)
worst=0
for i,f in enumerate(d['frames'],1):
 s.frame_set(i);m=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
 worst=max(worst,max((m.vertices[j].co-xyz(v)).length for j,v in f['samples']))
print('Worst sampled error against simulator (m)',worst,flush=True)
assert worst<.00002
s.frame_set(1)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.021,location=(0,-.82,.021));ball=bpy.context.object;ball.name='Contact reference';ball.data.materials.append(mat('White',(.94,.94,.94)))
for i,r in [(76,1),(77,0)]:ball.scale=(r,r,r);ball.keyframe_insert(data_path='scale',frame=i)
s.frame_set(1)
bpy.ops.mesh.primitive_plane_add(size=60);floor=bpy.context.object;floor.name='Studio';floor.data.materials.append(mat('Sage',(.082,.148,.115)))
s.world=bpy.data.worlds.new('Studio fill');s.world.color=(.35,.42,.49)
for pos,energy,size in [((3,-4,5),550,4),((-3,-2,2),280,3),((1,2,4),650,2)]:
 bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.data.energy=energy;o.data.shape='DISK';o.data.size=size
 o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(1.34,-5.7,1.52));s.camera=bpy.context.object
s.camera.rotation_euler=(Vector((0,0,1.03))-s.camera.location).to_track_quat('-Z','Y').to_euler()
s.camera.data.lens=52;s.render.resolution_x=1440;s.render.resolution_y=1080
s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active;space.overlay.show_overlays=False;space.shading.color_type='VERTEX';space.region_3d.view_perspective='CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=str(here/'Private-Range-Swing.blend'),compress=True)
