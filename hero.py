import streamlit as st

HTML = """<style>body{margin:0;overflow:hidden;font-family:sans-serif}canvas{display:block;border-radius:14px}
#t{position:absolute;top:18px;left:22px;color:#fff;font-size:26px;font-weight:700;text-shadow:0 2px 8px #000}
#t small{display:block;font-size:13px;font-weight:400;color:#ffd27a}</style>
<div id="t">Zippto Night Owl<small>Midnight to 4 AM: making money or losing it?</small></div>
<script src="https://cdn.jsdelivr.net/npm/three@0.149.0/build/three.min.js"></script>
<script>
const T=THREE,W=()=>innerWidth,H=300;
const R=new T.WebGLRenderer({antialias:true});R.setPixelRatio(Math.min(devicePixelRatio,2));R.setSize(W(),H);document.body.appendChild(R.domElement);
const S=new T.Scene();S.background=new T.Color(0x0b1026);S.fog=new T.Fog(0x0b1026,14,34);
const C=new T.PerspectiveCamera(38,W()/H,.1,100);
S.add(new T.HemisphereLight(0x8899ff,0x221100,.8));const d=new T.DirectionalLight(0xffffff,.8);d.position.set(3,6,5);S.add(d);
const M=(c,e)=>new T.MeshStandardMaterial({color:c,emissive:e||0,roughness:.5});
function add(g,m,x,y,z,p){const o=new T.Mesh(g,m);o.position.set(x,y,z);(p||S).add(o);return o}
const box=(w,h,d,c,x,y,z,p,e)=>add(new T.BoxGeometry(w,h,d),M(c,e),x,y,z,p);
const ball=(r,c,x,y,z,p,e)=>add(new T.SphereGeometry(r,24,16),M(c,e),x,y,z,p);
function limb(a,b,r,c,p){const A=new T.Vector3(...a),B=new T.Vector3(...b),v=B.clone().sub(A);
 const o=add(new T.CylinderGeometry(r,r,v.length(),12),M(c),0,0,0,p);o.position.copy(A).add(B).multiplyScalar(.5);
 o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),v.normalize())}
const bike=new T.Group();S.add(bike);
const wheels=[-1.15,1.25].map(x=>{const g=new T.Group();g.position.set(x,.42,0);bike.add(g);
 add(new T.TorusGeometry(.32,.12,12,32),M(0x151515),0,0,0,g);box(.5,.06,.06,0xcccccc,0,0,0,g);box(.06,.5,.06,0xcccccc,0,0,0,g);return g});
const O=0xffa000;
box(1.15,.48,.55,O,-.85,.82,0,bike);box(1.2,.12,.45,O,.2,.48,0,bike);box(1.05,.14,.42,0x222831,-.65,1.13,0,bike);
limb([.8,.5,0],[1.05,1.55,0],.17,O,bike);limb([1.05,1.4,0],[1.3,.5,0],.07,0x999999,bike);
limb([1.02,1.62,-.38],[1.02,1.62,.38],.04,0x222222,bike);ball(.14,0xfff3b0,1.22,1.48,0,bike,0xffdd66);
box(.75,.65,.65,0xc62828,-1.4,1.55,0,bike);box(.08,.69,.69,0x222222,-1.4,1.55,0,bike);
limb([-.55,1.28,0],[-.3,2,0],.23,0xff8f00,bike);
for(const z of[-.2,.2]){limb([-.55,1.25,z],[.15,1.25,z],.12,0x263b45,bike);limb([.15,1.25,z],[.35,.6,z],.1,0x263b45,bike);
 box(.3,.12,.16,0x111111,.45,.57,z,bike);limb([-.3,1.88,z*1.3],[.35,1.55,z*1.5],.08,0xffcc99,bike);limb([.35,1.55,z*1.5],[1,1.62,z*1.6],.07,0xffcc99,bike)}
ball(.24,0xffcc99,-.2,2.33,0,bike);ball(.28,0x1f3a4d,-.24,2.43,0,bike);
box(60,.1,5,0x1b1f2e,0,-.06,0);
const move=[];
for(let i=0;i<14;i++)move.push([box(1,.02,.1,0xffffff,i*2.6-18,0,1.2),7]);
for(let i=0;i<24;i++){const h=1.5+Math.random()*4,g=new T.Group();g.position.set(i*1.7-20,0,-4-Math.random()*3);S.add(g);
 box(1.3,h,1,0x1a2247,0,h/2,0,g);
 for(let y=.5;y<h-.3;y+=.55)for(let x=-.35;x<.5;x+=.35)if(Math.random()<.4)box(.15,.2,.02,0xffcc55,x,y,.52,g,0xffaa22);
 move.push([g,2])}
ball(.7,0xfff6d5,7,6,-10,S,0xbbb088);
let mx=0;addEventListener('mousemove',e=>mx=e.clientX/W()-.5);
addEventListener('resize',()=>{R.setSize(W(),H);C.aspect=W()/H;C.updateProjectionMatrix()});
const K=new T.Clock();
(function loop(){const dt=Math.min(K.getDelta(),.05),t=K.elapsedTime;
 wheels.forEach(w=>w.rotation.z-=dt*12);bike.position.y=Math.sin(t*9)*.025;
 for(const[o,v]of move){o.position.x-=v*dt;if(o.position.x<-20)o.position.x+=o.isGroup?40.8:36.4}
 C.position.set(2.5+mx*5,2.6,7.5);C.lookAt(0,1.4,0);R.render(S,C);requestAnimationFrame(loop)})();
</script>"""

def hero():
    if hasattr(st, 'iframe'):
        st.iframe(HTML, height=305)
    else:
        st.components.v1.html(HTML, height=305)
