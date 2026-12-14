// Run from the unpacked Android project, after building the Three.js runtime.
const fs=require('node:fs'),root=process.cwd()+'/app/src/main/assets/';
for(const f of ['three-runtime','players-blender','players'])require(root+f);
const R=require(root+'range3d'),S=require(root+'stadium'),T=R10Three;
const frames=[],parts=RangeCast.models.GolferHigh,names=[],layers=[];
let rig,geom;
for(let i=0;i<=112;i++){
 const t=i/60,g=R.geometry();g.skinning='close';
 const pose=S.swingPose(t);
 RangePlayers.draw(g,'Golfer',{x:0,y:0,z:0,angle:0,seed:3,height:1.76,pose,time:t,shirt:[.08,.41,.45]});
 const a=g.cast[0];
 rig??=RangePlayers.createSkin(T,a);rig.pose(a);geom=rig.mesh.geometry;
 if(!i){
  let base=0;
  for(const [joint,tag,verts,tris,w] of parts){
   layers.push([tris.length,tag]);
   for(let j=base;j<base+verts.length;j++){
    const attr=geom.attributes.skinIndex;
    names[attr.getX(j)]??=joint==='body'?'spine.'+attr.getX(j):joint;
    if(w)names[attr.getY(j)]??=w[0]
   }
   base+=verts.length;
  }
 }
 const samples=[];
 for(let j=0;j<geom.attributes.position.count;j+=43){
  const v=new T.Vector3().fromBufferAttribute(geom.attributes.position,j);
  rig.mesh.applyBoneTransform(j,v);samples.push([j,v.toArray()])
 }
 frames.push({bones:rig.mesh.skeleton.bones.map(b=>b.matrixWorld.toArray()),samples,pose})
}
const data={frames,names,layers,index:Array.from(geom.index.array)};
for(const k of ['skinIndex','skinWeight','position','color'])data[k]=Array.from(geom.attributes[k].array);
console.log(names);
fs.writeFileSync(__dirname+'/poses.json',JSON.stringify(data))
