/* BLOCO celular-whatsapp-3d: modelo iphone.glb (bloco vfx-iphone-device); tela redesenhada por tempo. */
import * as THREE from "https://cdn.jsdelivr.net/npm/three@0.184.0/+esm";
import {GLTFLoader} from "https://cdn.jsdelivr.net/npm/three@0.184.0/examples/jsm/loaders/GLTFLoader.js/+esm";
import {RoomEnvironment} from "https://cdn.jsdelivr.net/npm/three@0.184.0/examples/jsm/environments/RoomEnvironment.js/+esm";
export async function celular(CFG){
const CHAT=Object.assign({canvas:"celgl",host:"__celular",nome:"Loja",avatar:"media/avatar.png",msg:[
 {out:true, txt:"Oi! Vi o vídeo de vocês", at:.55, hora:"10:42"},
 {out:true, txt:"Segunda mensagem do cliente", at:1.05, hora:"10:42"},
 {out:false,txt:"Oi! Que bom!", at:2.45, hora:"10:43"},
 {out:false,txt:"Resposta da loja", at:2.85, hora:"10:43"}], lido:1.5, dig:[1.75,2.45],
 fecha:3.75, recua:4.3, recuoZ:-7, recuoY:1.9},CFG);
const host={},IG=CHAT.app=="instagram";
const W=1080,H=1920;
const carrega=src=>new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.onerror=()=>r(null);i.src=src;});
try{for(const [w,f] of [[800,"inter-800"],[700,"inter-700"],[500,"inter-500"]]){const ff=new FontFace("Inter",`url(fonts/${f}.woff2)`,{weight:String(w)});document.fonts.add(await ff.load());}}catch(e){console.error("[celular] fonte",e)}
const avatar=await carrega(CHAT.avatar);
const SC=2,SW=390,SH=844,tela=document.createElement("canvas");tela.width=SW*SC;tela.height=SH*SC;const g=tela.getContext("2d");
const cl=x=>Math.min(1,Math.max(0,x)),eo=x=>1-Math.pow(1-cl(x),3),io=x=>{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2},bk=x=>{x=cl(x);const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
function quebra(txt,max,font){g.font=font;const ws=txt.split(" "),ls=[];let l="";for(const w of ws){const t=l?l+" "+w:w;if(g.measureText(t).width>max&&l){ls.push(l);l=w}else l=t}ls.push(l);return ls;}
function rr(x,y,w,h,r){g.beginPath();g.roundRect(x,y,w,h,r);}
function ticks(x,y,cor){g.strokeStyle=cor;g.lineWidth=1.6;g.lineCap="round";g.lineJoin="round";for(const dx of [0,5]){g.beginPath();g.moveTo(x+dx,y);g.lineTo(x+dx+3,y+3.2);g.lineTo(x+dx+9,y-3.5);g.stroke();}}
function desenha(t){
 g.setTransform(SC,0,0,SC,0,0);g.fillStyle="#000";g.fillRect(0,0,SW,SH);
 g.save();rr(10,10,SW-20,SH-20,46);g.clip();
 g.fillStyle=IG?"#ffffff":"#EFE7DE";g.fillRect(0,0,SW,SH);
 g.fillStyle="rgba(160,140,110,.10)";if(!IG)for(let y=150;y<SH;y+=38)for(let x=(y/38%2)*19+14;x<SW;x+=38){g.beginPath();g.arc(x,y,2.2,0,7);g.fill();}
 g.fillStyle=IG?"#fafafa":"#008069";g.fillRect(0,0,SW,118);
 g.fillStyle=IG?"#111":"#fff";g.font="600 15px Inter";g.textAlign="left";g.fillText(CHAT.hora||"10:43",42,40);g.textAlign="right";g.fillText("5G",SW-44,40);g.textAlign="left";
 g.fillStyle="#000";rr(SW/2-56,20,112,32,16);g.fill();
 g.strokeStyle=IG?"#111":"#fff";g.lineWidth=2.6;g.lineCap="round";g.beginPath();g.moveTo(30,80);g.lineTo(22,89);g.lineTo(30,98);g.stroke();
 g.save();g.beginPath();g.arc(62,89,20,0,7);g.clip();
 if(avatar){const s=40/Math.min(avatar.width,avatar.height);g.drawImage(avatar,62-avatar.width*s/2,89-avatar.height*s/2,avatar.width*s,avatar.height*s);}else{g.fillStyle="#8a1c2b";g.fillRect(42,69,40,40);}
 g.restore();
 g.fillStyle=IG?"#111":"#fff";g.font="700 17px Inter";g.fillText(CHAT.nome,92,85);
 const dig=t>=CHAT.dig[0]&&t<CHAT.dig[1];g.font="500 13px Inter";g.fillStyle=IG?"#777":"rgba(255,255,255,.85)";g.fillText(dig?"digitando...":"online",92,104);
 g.strokeStyle=IG?"#111":"#fff";g.lineWidth=2;rr(SW-108,80,22,15,3);g.stroke();g.beginPath();g.moveTo(SW-86,87);g.lineTo(SW-78,82);g.lineTo(SW-78,93);g.closePath();g.stroke();
 g.beginPath();g.arc(SW-48,88,8,-.4,4.4);g.stroke();
 g.fillStyle="rgba(255,255,255,.92)";rr(SW/2-34,132,68,24,8);g.fill();g.fillStyle="#54656f";g.font="600 12px Inter";g.textAlign="center";g.fillText("HOJE",SW/2,149);g.textAlign="left";
 let y=172;const FT="500 22px Inter",LH=29,MAX=285;
 for(const m of CHAT.msg){
  if(t<m.at)continue;
  const ls=quebra(m.txt,MAX,FT);g.font=FT;const lw=Math.max(...ls.map(l=>g.measureText(l).width));
  const lado=m.out?76:52,um=ls.length===1&&lw+24+lado<SW-60,bw=Math.max(lw+24,m.out?130:100)+(um?lado:0), bh=ls.length*LH+(um?18:36);
  const k=bk((t-m.at)/.22),x=m.out?SW-18-bw:18;
  g.save();const ox=m.out?x+bw:x,oy=y+bh;g.translate(ox,oy);g.scale(.75+.25*k,.75+.25*k);g.translate(-ox,-oy);g.globalAlpha=cl((t-m.at)/.12);
  g.shadowColor="rgba(0,0,0,.12)";g.shadowBlur=2;g.shadowOffsetY=1;
  g.fillStyle=IG?(m.out?"#7638fa":"#efefef"):m.out?"#D9FDD3":"#ffffff";rr(x,y,bw,bh,IG?20:10);g.fill();g.shadowColor="transparent";
  g.fillStyle=IG&&m.out?"#fff":"#111b21";g.font=FT;ls.forEach((l,i)=>g.fillText(l,x+12,y+29+i*LH));
  g.font="500 11px Inter";g.fillStyle=IG?(m.out?"rgba(255,255,255,.75)":"#888"):"#667781";g.textAlign="right";g.fillText(m.hora,x+bw-(m.out?30:10),y+bh-8);g.textAlign="left";
  if(m.out&&!IG)ticks(x+bw-25,y+bh-13,t>=CHAT.lido?"#53BDEB":"#8696a0");
  g.restore();y+=bh+8;}
 if(dig){const k=bk((t-CHAT.dig[0])/.2);g.save();g.translate(18,y+40);g.scale(.75+.25*k,.75+.25*k);g.translate(-18,-(y+40));
  g.fillStyle=IG?"#efefef":"#fff";rr(18,y,70,40,10);g.fill();for(let i=0;i<3;i++){const b=Math.sin((t-CHAT.dig[0])*14-i*.9);g.fillStyle=`rgba(134,150,160,${.55+.35*Math.max(0,b)})`;g.beginPath();g.arc(38+i*15,y+20-Math.max(0,b)*4,4.5,0,7);g.fill();}
  g.restore();}
 g.fillStyle=IG?"#f1f1f1":"#fff";rr(14,SH-86,SW-86,50,25);g.fill();g.fillStyle="#8696a0";g.font="500 16px Inter";g.fillText("Mensagem",56,SH-55);
 g.fillStyle=IG?"#7638fa":"#00A884";g.beginPath();g.arc(SW-42,SH-61,25,0,7);g.fill();
 g.strokeStyle="#fff";g.lineWidth=2.4;rr(SW-47,SH-74,10,17,5);g.stroke();g.beginPath();g.arc(SW-42,SH-62,9,.2,Math.PI-.2);g.stroke();g.beginPath();g.moveTo(SW-42,SH-53);g.lineTo(SW-42,SH-48);g.stroke();
 g.fillStyle="#111";rr(SW/2-67,SH-22,134,5,3);g.fill();g.restore();}
desenha(0);
const texTela=new THREE.CanvasTexture(tela);texTela.colorSpace=THREE.SRGBColorSpace;texTela.anisotropy=8;
const renderer=new THREE.WebGLRenderer({canvas:document.getElementById(CHAT.canvas),antialias:true,alpha:true,preserveDrawingBuffer:true});
renderer.setPixelRatio(1);renderer.setSize(W,H,false);renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.setClearColor(0,0);
renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05;
const scene=new THREE.Scene();scene.environment=new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(),.04).texture;
const k1=new THREE.DirectionalLight(0xffe7c8,2.2);k1.position.set(-4,5,6);scene.add(k1);
const k2=new THREE.DirectionalLight(0xffffff,1.2);k2.position.set(5,-2,4);scene.add(k2);
const cam=new THREE.PerspectiveCamera(30,W/H,.1,100);cam.position.set(0,0,10);
const grupo=new THREE.Group();scene.add(grupo);
const gltf=await new GLTFLoader().loadAsync("models/iphone.glb");const m=gltf.scene;
{const box=new THREE.Box3().setFromObject(m),sz=box.getSize(new THREE.Vector3());m.scale.setScalar(3.2/sz.y);box.setFromObject(m);m.position.sub(box.getCenter(new THREE.Vector3()));}
m.traverse(c=>{if(!c.isMesh)return;if(c.name.indexOf("front-glass")===0){
 const ge=c.geometry;ge.computeBoundingBox();const bb=ge.boundingBox,pos=ge.attributes.position,w=bb.max.x-bb.min.x||1,h=bb.max.y-bb.min.y||1,uv=new Float32Array(pos.count*2);
 for(let i=0;i<pos.count;i++){uv[i*2]=(pos.getX(i)-bb.min.x)/w;uv[i*2+1]=(pos.getY(i)-bb.min.y)/h;}ge.setAttribute("uv",new THREE.BufferAttribute(uv,2));
 c.material=new THREE.MeshBasicMaterial({map:texTela,toneMapped:false});}});
m.updateWorldMatrix(true,true);
{const f=m.getObjectByName("front-glass"),b=m.getObjectByName("rear-window");if(f&&b){const fp=new THREE.Vector3(),bp=new THREE.Vector3();f.getWorldPosition(fp);b.getWorldPosition(bp);
 if(fp.z<bp.z){m.rotation.y+=Math.PI;texTela.wrapS=THREE.RepeatWrapping;texTela.repeat.x=-1;texTela.offset.x=1;}}}
grupo.add(m);
host.render=t=>{
 desenha(t);texTela.needsUpdate=true;
 const sobe=eo(t/.7),gira=eo(t/.85),perto=io((t-.25)/.75),recua=io((t-CHAT.fecha)/(CHAT.recua-CHAT.fecha));
 let z=3.15*perto+.2*cl((t-1)/1)*(1-recua),y=-7.5*(1-sobe);
 z=z*(1-recua)+CHAT.recuoZ*recua;y=y*(1-recua)+CHAT.recuoY*recua+Math.sin(t*2.2)*.05*recua;
 grupo.position.set(0,y,z);
 grupo.rotation.set(.22*(1-gira)+.05*recua+Math.sin(t*.9)*.06*(1-recua),-2.4*(1-gira)+Math.sin(t*1.15+.5)*.17*(1-recua)-.24*recua+Math.sin(t*1.1)*.06*recua,-.12*(1-gira)+.03*recua);
 renderer.render(scene,cam);};
host.render(0);host.canvas=renderer.domElement;return host;
}
