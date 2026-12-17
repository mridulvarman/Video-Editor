import * as T from './node_modules/three/build/three.module.js'
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
renderer.setSize(960,840)
const cam=new T.PerspectiveCamera(32,960/840,.1,60),s=new T.Scene()
cam.position.set(0,1,13);cam.lookAt(0,0,0)
const light=(x,y,z,k)=>{let l=new T.DirectionalLight(0xfff5df,k);l.position.set(x,y,z);s.add(l)}
light(-4,8,5,3);light(6,1,4,1.2);light(3,3,-5,3)
s.add(new T.HemisphereLight(0xffffff,0x9d8270,1.8))
function group(parent=s){let g=new T.Group();parent.add(g);return g}
let brass=0xd79b38,black=0x242832,red=0xe43918,blue=0x154ab6,ivory=0xede3c9
function mesh(g,geo,col,x,y,z){
 let m=new T.Mesh(geo,new T.MeshStandardMaterial({color:col,metalness:col===brass?.48:.11,roughness:.36,side:T.DoubleSide}))
 m.position.set(x,y,z);g.add(m);return m
}
function cyl(g,x,y,z,a,b,h,col=brass){return mesh(g,new T.CylinderGeometry(a,b,h,48),col,x,y,z)}
function ball(g,x,y,z,r,col){return mesh(g,new T.SphereGeometry(r,36,24),col,x,y,z)}
function rod(g,a,b,r,col){
 let l=new T.Vector3(...a),v=new T.Vector3(...b).sub(l),c=l.clone().addScaledVector(v,.5)
 let m=cyl(g,c.x,c.y,c.z,r,r,v.length(),col)
 m.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),v.normalize());return m
}
let sign=group(),boards=[]
cyl(sign,0,-.1,0,.108,.108,5.56);ball(sign,0,2.78,0,.2,brass)
cyl(sign,0,-2.93,0,.54,.82,.25,black);cyl(sign,0,-2.75,0,.33,.43,.16)
for(let j=0;j<3;j++){
 let g=group(sign);boards.push(g);g.position.y=1.89-1.47*j
 let shape=new T.Shape();shape.moveTo(-2.72,-.54);shape.lineTo(2.08,-.54);shape.lineTo(2.76,0);shape.lineTo(2.08,.54);shape.lineTo(-2.72,.54);shape.closePath()
 mesh(g,new T.ExtrudeGeometry(shape,{depth:.14,bevelThickness:.044,bevelSize:.042,bevelSegments:4}),[red,blue,ivory][j],0,0,.14)
 for(let a of [-.18,.18])ball(g,0,a,.34,.062,brass)
 for(let a of [1.01,1.48])for(let h of [-1,1])rod(g,[a,h*.29,.34],[a+.33,0,.34],.045,j===2?black:ivory)
}
let scale=group(),beam=group(scale);beam.position.y=1.32
cyl(scale,0,-2.56,0,1.24,1.46,.29,black);cyl(scale,0,-2.35,0,1,1.12,.13)
cyl(scale,0,-.42,0,.085,.25,3.87)
for(let y of [-2.15,-1.95,.97,1.33,1.59])cyl(scale,0,y,0,.24,.24,.11)
ball(scale,0,1.93,0,.22,brass)
rod(beam,[-2.72,0,0],[2.72,0,0],.09,brass);ball(beam,0,0,.18,.23,black)
let trays=[]
for(let side of [-1,1]){
 let g=group(beam);trays.push(g);g.position.x=side*2.6;ball(g,0,0,0,.14,brass)
 for(let j=0;j<3;j++){let a=j*2*Math.PI/3+.6;rod(g,[0,0,0],[.94*Math.cos(a),-2.58,.94*Math.sin(a)],.017,black)}
 cyl(g,0,-2.74,0,.98,.53,.32)
 cyl(g,0,-2.55,0,1,1,.065,black)
 ball(g,0,-2.09,0,.44,side>0?red:blue)
}
let comp=group();const r=2.48
rod(comp,[0,0,0],[r/2,1.44,1.99],.09,black);rod(comp,[r,0,0],[r/2,1.44,1.99],.098,brass)
rod(comp,[r/2,1.44,1.99],[r/2,1.44,2.63],.089,black)
ball(comp,r/2,1.44,1.99,.24,brass);ball(comp,0,0,0,.135,red);ball(comp,r,0,0,.094,blue)
let circle=mesh(s,new T.RingGeometry(r-.026,r+.026,1800),blue,0,0,-.01)
function ease(x){x=Math.min(1,Math.max(0,x));return x*x*(3-2*x)}
window.draw=(i,q)=>{
 sign.visible=i===1;scale.visible=i===8;comp.visible=circle.visible=i===13
 renderer.setClearColor(i===1?0x141312:0xefecd0+16)
 cam.position.y=i===13?0:1.28;cam.lookAt(0,0,0)
 boards.forEach((g,j)=>{const z=q-j*.205;g.rotation.z=j===1?Math.PI:0;g.rotation.y=(.93-1.24*ease(z/.85))*(j===1?-1:1)+.28*ease((q-1.3)/1.6)})
 scale.rotation.y=-.24+.42*ease(q/3.14)
 beam.rotation.z=.294*(1-ease(q/1.5))-.066*Math.sin(Math.max(0,q-1.15)*6)*Math.exp(-Math.max(0,q-1.15)*1.8)
 trays.forEach(g=>g.rotation.z=-beam.rotation.z+.05*Math.sin(6*q)*Math.exp(-q))
 let f=ease(q/1.91);comp.rotation.z=f*Math.PI*2;circle.geometry.setDrawRange(0,6*Math.floor(1800*f))
 renderer.render(s,cam);return renderer.domElement.toDataURL('image/jpeg',.97).split(',')[1]
}

