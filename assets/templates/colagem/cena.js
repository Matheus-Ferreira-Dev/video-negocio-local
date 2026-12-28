// Template COLAGEM . Textos, cores e peças vêm de window.COLAGEM (colagem.json via colagem.py).
// Colagem 2.5D: uma câmera só, em loop. Tudo é função do tempo; o mundo anda a 12 q/s (stop-motion, como a referência).
const DUR=30,W=1080,H=1920,F=1500,CAMH=1200,PASSO=/fluido/.test(location.search)?0:1/12;
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),pr=(t,a,b)=>cl((t-a)/(b-a)),mix=(a,b,p)=>a+(b-a)*p;
const io=p=>p*p*p*(p*(p*6-15)+10),out=p=>1-Math.pow(1-p,4),inn=p=>p*p*p,bk=p=>{const c=1.5;return 1+(c+1)*Math.pow(p-1,3)+c*Math.pow(p-1,2)};
const rd=i=>{const s=Math.sin(i*127.1+3.7)*43758.5453;return s-Math.floor(s)};
const V=window.COLAGEM,C=V.cores,COR=(n,d)=>C[n]||n||d,CEU=V.ceu,MOTO=V.veiculo!=='caixa';
const cabe=(txt,px,max,fo='400',fam='An')=>{g.font=`${fo} ${px}px ${fam}`;const w=Math.max(...[].concat(txt).map(s=>g.measureText(s).width));return w>max?px*max/w:px};
const cv=document.createElement('canvas');cv.width=W;cv.height=H;const g=cv.getContext('2d');
const I={},espera=[];
document.querySelectorAll('#kit img').forEach(i=>espera.push(new Promise(ok=>{const f=()=>{I[i.dataset.kit]=i;ok()};if(i.complete&&i.naturalWidth)f();else{i.addEventListener('load',f);let n=0;const o=i.getAttribute('src');i.addEventListener('error',()=>{if(n++<6)i.src=o+'?r='+n;else{console.error('imagem não carregou: '+o);ok()}});if(i.complete)i.src=o+'?r=0'}})));
espera.push(...['400 100px An','400 100px Be','600 100px Ca','700 50px In','800 50px In'].map(f=>document.fonts.load(f,'ÃÇ?')));

/* ---------- pós: retícula, papel, vinheta (WebGL) ---------- */
const gl=document.getElementById('gl').getContext('webgl',{preserveDrawingBuffer:true,antialias:false});
const sh=(k,s)=>{const x=gl.createShader(k);gl.shaderSource(x,s);gl.compileShader(x);if(!gl.getShaderParameter(x,gl.COMPILE_STATUS))console.error(gl.getShaderInfoLog(x));return x};
const P=gl.createProgram();gl.attachShader(P,sh(gl.VERTEX_SHADER,'attribute vec2 a;varying vec2 v;void main(){v=vec2(a.x*.5+.5,.5-a.y*.5);gl_Position=vec4(a,0.,1.);}'));
gl.attachShader(P,sh(gl.FRAGMENT_SHADER,`precision highp float;varying vec2 v;uniform sampler2D T;uniform float q,k;
float h(vec2 p){vec3 p3=fract(vec3(p.xyx)*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
void main(){vec2 r=vec2(1080.,1920.),p=v*r;vec3 c=vec3(texture2D(T,v+vec2(1.3,0.)/r).r,texture2D(T,v).g,texture2D(T,v-vec2(1.3,0.)/r).b);
float l=dot(c,vec3(.3,.59,.11));vec2 u=vec2(p.x+p.y,p.x-p.y)*.70710678*6.2831853/8.;float s=(cos(u.x)*cos(u.y)+1.)*.5;
float d=clamp((s-(.12+.98*l))*5.,0.,1.);c=mix(c,vec3(.11,.06,.135),d*.46*k);
c+=(h(floor(p/1.5)+q*37.)-.5)*.085+(h(floor(p/vec2(90.,3.))+7.)-.5)*.012;
float e=length((v-.5)*vec2(1.25,1.55));c*=1.-.55*smoothstep(.5,1.15,e);gl_FragColor=vec4(c,1.);}`));
gl.linkProgram(P);gl.useProgram(P);gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
gl.enableVertexAttribArray(0);gl.bindAttribLocation(P,0,'a');gl.vertexAttribPointer(gl.getAttribLocation(P,'a'),2,gl.FLOAT,false,0,0);
gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());for(const [a,b] of [[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE],[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR]])gl.texParameteri(gl.TEXTURE_2D,a,b);
const uq=gl.getUniformLocation(P,'q'),uk=gl.getUniformLocation(P,'k');

/* ---------- peças ---------- */
const em=(x,y,r,s,f)=>{g.save();g.translate(x,y);g.rotate(r);g.scale(s,s);f();g.restore()};
const sombra=(b,y,c='#1c0f2266')=>{g.shadowColor=c;g.shadowBlur=b;g.shadowOffsetY=y},semS=()=>{g.shadowColor='transparent';g.shadowBlur=0;g.shadowOffsetY=0};
function placa(w,h,linhas,o={}){ // centro na origem
  const f=o.f||C.cr,tx=o.t||C.ink;
  if(!o.semcabo){const q=g.createLinearGradient(-20,0,20,0);q.addColorStop(0,'#b5763a');q.addColorStop(1,'#64371a');g.fillStyle=q;g.fillRect(-18,h/2-30,36,o.cabo||900)}
  sombra(26,14);g.fillStyle=f;g.fillRect(-w/2,-h/2,w,h);semS();
  if(o.borda){g.strokeStyle=tx;g.lineWidth=13;g.strokeRect(-w/2+30,-h/2+30,w-60,h-60)}
  g.fillStyle=tx;g.textAlign='center';g.textBaseline='middle';const px=cabe(linhas,o.px,w-(o.borda?96:30),o.fo==='Ca'?600:400,o.fo||'An'),lh=px*(o.lh||1.16);
  linhas.forEach((l,i)=>{g.font=`${o.fo==='Ca'?600:400} ${px}px ${o.fo||'An'}`;g.fillText(l,0,(i-(linhas.length-1)/2)*lh+px*.03)})}
function hero(cx,cy,w,gap,rot,cam=[1,1,1,1,1]){ // gap 0..1 abre; camadas de baixo para cima
  const n=V.camadas,k=w/1080,off=n===5?[-215,-105,8,122,205]:Array.from({length:n},(_,i)=>n<2?0:-205+410*i/(n-1));
  for(let i=n-1;i>=0;i--){const im=I['c'+i],q=cam[i]??1;if(q<=0)continue;
    const F2=V.fatias&&V.fatias[i],fx=F2?F2[0]*150*gap*k:0,fy=F2?F2[1]*150*gap*k:off[i]*gap*k;em(cx,cy,rot+gap*(rd(i+4)-.5)*(F2?.05:.10),1,()=>{sombra(24*k,16*k,'#1c0f2299');g.globalAlpha=cl(q*4);
      g.drawImage(im,-540*k-20*k+fx,-545*k+fy-(1-q)*900,im.naturalWidth*k,im.naturalHeight*k);g.globalAlpha=1;semS()})}}
function etiqueta(x,y,txt,p,lado,alvo,cor=C.cr,ct=C.ink){if(p<=0)return;const s=bk(p);
  g.strokeStyle=C.ink;g.lineWidth=11;g.lineCap='round';g.beginPath();g.moveTo(x,y);g.lineTo(mix(x,alvo[0],out(p)),mix(y,alvo[1],out(p)));g.stroke();g.strokeStyle=C.cr;g.lineWidth=5;g.stroke();
  if(p>.5){g.fillStyle=C.ink;g.beginPath();g.arc(...alvo,15,0,7);g.fill();g.fillStyle=C.am;g.beginPath();g.arc(...alvo,9,0,7);g.fill()}
  em(x,y,lado*.05,s,()=>{g.font='400 50px An';g.textAlign='center';g.textBaseline='middle';const w=g.measureText(txt).width+44;sombra(18,8);g.fillStyle=cor;g.fillRect(-w/2,-41,w,82);semS();g.fillStyle=ct;g.fillText(txt,0,3)})}
function aviao(x,y,t){ // faixa ondulada, desenhada em fatias
  const txt=V.faixa_aviao,fw=860,fh=112;
  if(!aviao.f){const c=aviao.f=document.createElement('canvas');c.width=fw;c.height=fh;const q=c.getContext('2d');q.fillStyle=C.cr;q.fillRect(0,0,fw,fh);q.fillStyle=C.ink;q.font=`400 ${cabe(txt,74,fw-60)}px An`;q.textAlign='center';q.textBaseline='middle';q.fillText(txt,fw/2,fh/2+3)}
  const on=u=>Math.sin(u/140-t*6)*cl(u/260)*26;
  g.strokeStyle=C.ink;g.lineWidth=4;g.beginPath();g.moveTo(x+110,y-10);g.lineTo(x+215,y-52);g.moveTo(x+110,y-10);g.lineTo(x+215,y+50);g.stroke();
  for(let u=0;u<fw;u+=6){const a=on(u);g.drawImage(aviao.f,u,0,7,fh,x+215+u,y-fh/2+a,7,fh);const lu=(on(u+6)-a);g.fillStyle=lu>0?`rgba(28,15,34,${cl(lu*.12,0,.22)})`:`rgba(255,255,255,${cl(-lu*.12,0,.2)})`;g.fillRect(x+215+u,y-fh/2+a,6.4,fh)}
  em(x,y,.05+Math.sin(t*3)*.03,1.15,()=>{const p=d=>new Path2D(d);g.fillStyle=C.ink;g.fill(p('M-20 14L-40 92L0 92L34 14Z'));sombra(10,6);g.fillStyle=C.rd;g.fill(p('M-80 0Q0 -34 100 -8L112 -46L132 -46L126 12Q10 40 -70 18Z'));semS();g.fillStyle='#fff2d2';g.fill(p('M-52 -9Q-30 -27 -8 -21L-12 -6Z'));g.fillStyle=C.ink;g.fill(p('M-22 -8L-46 -120L6 -120L36 -8Z'));g.globalAlpha=.55;g.fillRect(-90,-46+rd(Math.floor(t*12))*8,7,104);g.globalAlpha=1})}

/* ---------- multidão ---------- */
const POV=[];{let n=0,z=1750;const d1=z=>z+5150;while(z>-3750){const d=d1(z),m=760*d/F+120,pas=330;let x=-m+(n%2)*pas/2;
  while(x<m){n++;POV.push({z:z+rd(n)*60,x:x+(rd(n+9)-.5)*90,k:'p'+(rd(n+31)>.86?8+Math.floor(rd(n+5)*3):Math.floor(rd(n+17)*8)),s:.94+rd(n+2)*.2,f:rd(n+77)>.5?1:-1,n});x+=pas}z-=d*.115;n++}}
const PL=[{z:900,x:-1560,l:V.cartazes[0],w:430,h:230,px:150,o:{fo:'Ca'},k:'s0',r:-.12},{z:500,x:1560,l:V.cartazes[1],w:440,h:330,px:120,o:{f:C.rd,t:C.cr},k:'s1',r:.1},
 {z:-700,x:-540,l:V.cartazes[2],w:560,h:360,px:138,o:{f:C.ink,t:C.am},k:'s1',r:-.13},{z:-300,x:480,l:V.cartazes[3],w:460,h:330,px:128,o:{borda:0},k:'s0',r:.08},{z:-2700,x:560,l:V.cartazes[4],w:420,h:310,px:122,o:{},k:'s0',r:-.07}];
const CENA=[...POV.map(p=>({...p,tipo:'p'})),...PL.map((p,i)=>({...p,tipo:'pl',n:900+i})),{z:6000,tipo:'mono'},{z:4500,tipo:'moto'},
 ...[[-2900,5200,1],[2900,5200,-1],[-2050,3600,-1],[2150,3300,1],[-3900,6400,1],[3900,6500,1]].map(([x,z,f])=>({x,z,f,tipo:'arv'}))].sort((a,b)=>b.z-a.z);

function mundo(t,T){ // t pode ser negativo (emenda do loop)
  const rec=io(pr(t,1.45,3.75)),D=Math.exp(mix(Math.log(4000),Math.log(10900),rec))*(1+.03*pr(t,-1,1.6)+.035*pr(t,3.6,9)),cz=6000-D;
  const py=mix(925,770,rec),rol=mix(-.01,.085,io(pr(t,1.5,2.7)))-.05*io(pr(t,2.7,5.2)),cx=mix(0,60,rec)+Math.sin(t*.5)*14,q=Math.floor(T*12);
  g.save();g.translate(W/2,H/2);g.rotate(rol);g.translate(-W/2,-H/2);
  const s0=F/D,mx=540-cx*s0,my=py+CAMH*s0-1150*s0;
  let q1=g.createRadialGradient(mx,my,0,mx,my,1500);q1.addColorStop(0,CEU[0]);q1.addColorStop(.4,CEU[1]);q1.addColorStop(1,CEU[2]);g.fillStyle=q1;g.fillRect(-500,-500,2100,2900);
  g.fillStyle=CEU[3];for(let i=0;i<20;i++){const a=i*Math.PI/10+T*Math.PI/10/15*4;g.beginPath();g.moveTo(mx,my);g.lineTo(mx+Math.cos(a)*2600,my+Math.sin(a)*2600);g.lineTo(mx+Math.cos(a+.13)*2600,my+Math.sin(a+.13)*2600);g.fill()}
  for(let i=0;i<9;i++){const x=(rd(i)*1500+T*(40+rd(i+3)*50))%1500-200,y=300+rd(i+8)*430+Math.sin(T*2+i)*12-(1-rec)*250,a=5+9*Math.abs(Math.sin(q*.9+i)),z=.7+rd(i+5)*.7;g.strokeStyle=C.ink;g.lineWidth=5*z;g.beginPath();g.moveTo(x-17*z,y-a*z);g.quadraticCurveTo(x-5*z,y-a*z*.6,x,y);g.quadraticCurveTo(x+5*z,y-a*z*.6,x+17*z,y-a*z);g.stroke()}
  q1=g.createLinearGradient(0,py,0,2100);q1.addColorStop(0,'#d9b98a');q1.addColorStop(.25,'#ecd5a6');q1.addColorStop(1,'#c99a5c');g.fillStyle=q1;g.fillRect(-500,py+34*s0/.1375,2100,2000);
  for(const e of CENA){const d=e.z-cz;if(d<240)continue;const s=F/d;let x=540+((e.x||0)-cx)*s,y=py+CAMH*s;
    if(e.tipo==='mono'){const w=2450*s,h=w*I.mono.naturalHeight/I.mono.naturalWidth;g.fillStyle='rgba(28,15,34,.34)';g.beginPath();g.ellipse(x,y-50*s,w*.5,130*s,0,0,7);g.fill();g.drawImage(I.mono,x-w/2,y-h,w,h)}
    else if(e.tipo==='moto'){if(!MOTO)continue;const mv=mix(2300,330,out(pr(t,.25,1.35)))-pr(t,1.35,9)*2600;x=540+(mv-cx)*s;const w=1040*s,h=w*I.moto.naturalHeight/I.moto.naturalWidth,b=(rd(q)-.5)*9*s;g.fillStyle='rgba(28,15,34,.35)';g.beginPath();g.ellipse(x,y,w*.46,34*s,0,0,7);g.fill();g.drawImage(I.moto,x-w/2,y-h+b,w,h);const m=w/1174;BAU(x-w/2+978*m,y-h+b+356*m,392*m)}
    else if(e.tipo==='arv'){const w=1250*s,h=w*I.arvore.naturalHeight/I.arvore.naturalWidth;em(x,y,Math.sin(T*1.6+e.x)*.012,1,()=>{g.scale(e.f,1);g.drawImage(I.arvore,-w/2,-h*1.02,w,h)})}
    else{const im=I[e.k],pul=e.tipo==='pl'||/p(8|9|10)/.test(e.k)?Math.abs(Math.sin(T*Math.PI*2.2+e.n))*46:Math.abs(Math.sin(T*Math.PI*1.1+e.n*1.7))*16,w=430*s*(e.s||1.05),h=w*im.naturalHeight/im.naturalWidth,sub=(1-out(pr(t,1.35+rd(e.n)*.5,2.3+rd(e.n)*.7)))*500*s;
      if(y-h>2100||x<-w-300||x>W+w+300)continue;y+=sub-pul*s;
      if(e.tipo==='pl')em(x,y-h*.965-e.h*.42*s,e.r+Math.sin(q*.75+e.n)*.05,s,()=>placa(e.w,e.h,e.l,{px:e.px,cabo:330,...e.o}));
      em(x,y,Math.sin(q*.5+e.n)*.018,1,()=>{g.scale(e.f||1,1);g.fillStyle=e.tipo==='pl'?'#3a2f48':C.multi;g.fillRect(-w*.42,-6*s,w*.84,900*s);g.drawImage(im,-w/2,-h,w,h)})}}
  g.restore();
  // placas do gancho: já estão entrando no primeiro quadro
  const e1=bk(pr(t,-.28,.42)),s1=inn(pr(t,1.35,2.0)),bal=Math.sin(q*.8)*.012;
  if(s1<1&&t>-.4){em(mix(1500,775,e1)+s1*900,mix(700,760,e1)+s1*300,mix(-.12,-.47,e1)+bal+s1*.7,1,()=>placa(640,450,V.gancho[0],{px:152,borda:1}));
    em(mix(-420,300,e1)-s1*900,mix(1330,1235,e1)+s1*380,mix(-.95,-.58,e1)-bal-s1*.6,1,()=>placa(680,430,V.gancho[1],{px:166,f:C.rd,t:C.cr}))}
}
function primeiro(t,T){
  const px=t<4.7?mix(1240,20,out(pr(t,3.1,4.7))*.6+.4*pr(t,3.1,4.7)):t<5.9?mix(20,-190,pr(t,4.7,5.9)):mix(-190,-1300,inn(pr(t,5.9,6.9))*.7+.3*pr(t,5.9,6.9));
  let et=null;const ent=pr(t,4.35,5.15);if(ent>0){const ab=bk(pr(t,5.75,6.45))-.0,me=inn(pr(t,8.15,9.05)),z=1+me*7,fl=Math.sin(T*2.1)*9,cx=mix(1750,540,bk(ent)),cy=1015+fl;
    const esc=.34*out(ent)*(1-me);const ve=g.createLinearGradient(0,640,0,900);ve.addColorStop(0,'rgba(40,4,14,0)');ve.addColorStop(1,`rgba(40,4,14,${esc})`);g.fillStyle=ve;g.fillRect(0,0,W,H);
    const k=pr(t,5.75,6.45)<=0?0:ab,ox=540,oy=1012;g.save();g.translate(ox,oy);g.scale(z,z);g.translate(-ox,-oy);
    if(me>0){const h=me*1100;g.fillStyle=C.rd;g.beginPath();g.ellipse(540,1012,mix(0,900,Math.sqrt(me)),h*.5,0,0,7);g.fill()}
    const w=770,gp=k*1.06;hero(cx,cy,w,gp+me*1.1,mix(.5,-.045,out(ent))+Math.sin(T*1.3)*.012);g.restore();
    if(me<=0)et=()=>{const L=(a,f)=>pr(t,a,a+.3)*(1-pr(t,7.85,8.1)),y=cy;
      V.etiquetas.forEach((e,i)=>etiqueta(e.x,y+e.y,e.txt,L(6.35+i*.25),e.x<540?-1:1,[e.alvo[0],y+e.alvo[1]],COR(e.cor,C.cr),e.cor==='rd'?C.cr:C.ink))}}
  if(t>3&&t<7)aviao(px,440+Math.sin(T*1.7)*18,T);
  // folhagem desfocada na frente (profundidade)
  const fo=out(pr(t,4.9,5.9))*(1-inn(pr(t,7.95,8.6)));if(fo>0&&V.frente.length){const F3=V.frente,N=i=>'fr'+i%F3.length,f=(n,x,y,dx,dy,w,r)=>em(x+dx*(1-fo),y+dy*(1-fo)+Math.sin(T*1.4+x)*10,r+Math.sin(T*1.1+y)*.04,1,()=>g.drawImage(I[n],-w/2,-w/2*I[n].naturalHeight/I[n].naturalWidth,w,w*I[n].naturalHeight/I[n].naturalWidth));
    f(N(0),-40,1640,-700,300,760,.4);f(N(1),1120,1700,700,300,820,2.1);f(N(2),1090,1450,800,100,430,.2);f(N(1),-90,560,-700,-200,520,1.2);f(N(0),1160,640,700,-200,500,2.7)}
  if(et)et();
  const vm=pr(t,8.8,9);if(vm>0){g.globalAlpha=vm;g.fillStyle=C.rd;g.fillRect(0,0,W,H);g.globalAlpha=1}
}
function hud(a){if(a<=0)return;g.globalAlpha=a;for(const [x,al,s] of [[56,'left',V.handle],[W-56,'right',V.local]]){g.font='700 30px In';g.textAlign=al;g.textBaseline='middle';const w=g.measureText(s).width+36,x0=al==='left'?x-18:x-w+18;g.fillStyle='rgba(28,15,34,.82)';g.beginPath();g.roundRect(x0,226,w,54,27);g.fill();g.fillStyle=C.cr;g.fillText(s,x,254)}g.globalAlpha=1}
function fim(t){
  g.fillStyle=C.rd;g.fillRect(0,0,W,H);g.fillStyle='rgba(255,150,30,.20)';for(let i=0;i<18;i++){const a=i*Math.PI/9+t*.16;g.beginPath();g.moveTo(540,900);g.lineTo(540+Math.cos(a)*1700,900+Math.sin(a)*1700);g.lineTo(540+Math.cos(a+.17)*1700,900+Math.sin(a+.17)*1700);g.fill()}
  const b=(a,d=.45)=>bk(pr(t,a,a+d));
  let p=b(9.05);if(p>0)em(540,362,mix(-1.2,Math.sin(t*1.3)*.03,p),p,()=>{sombra(30,14);g.drawImage(I.logo,-140,-140,280,280);semS()});
  g.fillStyle=C.cr;g.textAlign='center';g.textBaseline='middle';{const pal=V.cta.split(' '),px=cabe(V.cta,176,940),esp=px*.3;g.font=`400 ${px}px An`;const ws=pal.map(s=>g.measureText(s).width),tot=ws.reduce((a,b)=>a+b,0)+esp*(pal.length-1);let x0=-tot/2;pal.forEach((s,i)=>{const x=x0+ws[i]/2,a=9.3+i*.12;x0+=ws[i]+esp;const q=pr(t,a,a+.32);if(q>0)em(540+x,622+(1-out(q))*160,(1-bk(q))*.35,1,()=>{g.font=`400 ${px}px An`;g.globalAlpha=cl(q*3);sombra(18,10);g.fillText(s,0,0);semS();g.globalAlpha=1})})}
  const PC=V.camadas>5?.7/V.camadas:.14;
  const cai=Array.from({length:V.camadas},(_,i)=>V.camadas-1-i).reduce((o,c,i)=>{const q=pr(t,9.75+i*PC,10.1+i*PC);o[c]=q*q;return o},[]),bat=Array.from({length:V.camadas},(_,i)=>i).reduce((s,i)=>{const u=t-(10.1+i*PC);return s+(u>0?Math.exp(-u*11)*Math.sin(u*34)*.05:0)},0);
  if(t>9.75){g.save();g.translate(540,1190);g.scale(1+bat,1-bat);g.translate(-540,-1190);g.fillStyle='rgba(40,2,8,.45)';g.beginPath();g.ellipse(540,1172,270*pr(t,9.8,10.2),30,0,0,7);g.fill();hero(540,966+Math.sin(t*2)*4*pr(t,10.8,11.4),490,.10+.10*Math.sin((t-11)*1.5)*pr(t,11,12),-.03,cai);g.restore()}
  const bt=b(10.75,.5),ap=[11.75,13].reduce((s,a)=>s+Math.sin(Math.PI*pr(t,a,a+.3)),0);
  if(bt>0)em(540,1292,0,bt*(1-.055*ap),()=>{sombra(34,16);g.fillStyle=ap>.3?'#17924a':'#1fae58';g.beginPath();g.roundRect(-460,-75,920,150,75);g.fill();semS();
    g.fillStyle='#fff';g.font=`800 ${cabe(V.botao,58,660,'800','In')}px In`;g.textAlign='center';g.fillText(V.botao,44,3);
    g.strokeStyle='#fff';g.lineWidth=8;g.beginPath();g.arc(-318,-2,33,2.55,2.55+5.75);g.stroke();g.beginPath();g.moveTo(-347,14);g.lineTo(-356,40);g.lineTo(-328,30);g.fillStyle='#fff';g.fill();g.stroke();
    g.lineWidth=11;g.lineCap='round';g.beginPath();g.moveTo(-331,-14);g.quadraticCurveTo(-328,10,-304,13);g.stroke();
    const br=((t-10.75)%2.2)/1.1;if(br<1){g.save();g.beginPath();g.roundRect(-460,-75,920,150,75);g.clip();g.fillStyle='rgba(255,255,255,.22)';g.translate(mix(-620,620,br),0);g.transform(1,0,-.5,1,0,0);g.fillRect(-50,-90,100,180);g.restore()}});
  [11.75,13].forEach(a=>{const q=pr(t,a+.1,a+.75);if(q>0&&q<1){g.globalAlpha=1-q;g.strokeStyle='#fff';g.lineWidth=8*(1-q);g.beginPath();g.roundRect(80-q*60,1217-q*46,920+q*120,150+q*92,75+q*46);g.stroke();g.globalAlpha=1}});
  const nu=V.whatsapp;g.font=`400 ${cabe(nu,118,960)}px An`;let x=540-g.measureText(nu).width/2;g.textAlign='left';[...nu].forEach((c,i)=>{const q=pr(t,11+i*.03,11.3+i*.03);g.fillStyle=C.cr;g.globalAlpha=q;g.fillText(c,x,1456+(1-out(q))*60);x+=g.measureText(c).width});g.globalAlpha=1}

/* ---------- cenas novas (10,55–24,05 s) ---------- */
const raios=(x,y,cor,giro,n=18)=>{g.fillStyle=cor;for(let i=0;i<n;i++){const a=i*Math.PI*2/n+giro;g.beginPath();g.moveTo(x,y);g.lineTo(x+Math.cos(a)*2300,y+Math.sin(a)*2300);g.lineTo(x+Math.cos(a+Math.PI/n)*2300,y+Math.sin(a+Math.PI/n)*2300);g.fill()}};
const recorte=(n,x,y,w,r=0,s=1)=>{const im=I[n],h=w*im.naturalHeight/im.naturalWidth;em(x,y,r,s,()=>{sombra(30,20,'#1c0f22aa');g.drawImage(im,-w/2,-h/2,w,h);semS()})};
const cabecas=(X,T,y,s,cor)=>{const q=Math.floor(T*12),p=300*s,i0=Math.floor((X-300)/p);for(let i=i0;i<i0+1500/p;i++){const k=rd(i+400)>.72?8+Math.floor(rd(i+5)*3):Math.floor(rd(i+17)*8),im=I['p'+k],w=430*s,h=w*im.naturalHeight/im.naturalWidth,pu=Math.abs(Math.sin(T*Math.PI*2.1+i*1.9))*(k>7?60:26)*s;
  em(i*p-X,y-pu,Math.sin(q*.5+i)*.02,1,()=>{g.scale(rd(i+70)>.5?1:-1,1);g.fillStyle=cor;g.fillRect(-w*.42,-8,w*.84,700);g.drawImage(im,-w/2,-h,w,h)})}};
const EST=V.desfile.map((e,i)=>({...e,k:'d'+i,px:0,...[{a:10.5,f:C.rd,r:'rgba(255,190,90,.20)',t:C.cr,c:C.am},{a:12.35,f:C.am,r:C.raio2,t:C.ink,c:C.rd},{a:14.2,f:CEU[1],r:CEU[3],t:C.rd,c:C.ink}][i]}));
function desfile(t,T){
  const L=1400,X=L*(io(pr(t,12.0,12.5))+io(pr(t,13.85,14.35)))+Math.sin(t*1.1)*10,caindo=inn(pr(t,15.75,16.15));
  EST.forEach((e,i)=>{const x0=i*L-X+540;if(x0<-1300||x0>2400)return;const u=t-e.a,ap=i?1:bk(pr(t,10.5,10.95));
    g.save();g.beginPath();g.moveTo(x0-L/2-50,0);g.lineTo(x0+L/2-50,0);g.lineTo(x0+L/2+50,H);g.lineTo(x0-L/2+50,H);g.clip();
    g.fillStyle=e.f;g.fillRect(x0-800,0,1600,H);raios(x0,860,e.r,T*.13);
    // palavra vazada correndo atrás
    g.font='400 300px An';g.textAlign='left';g.textBaseline='middle';g.lineWidth=5;g.strokeStyle=e.t;g.globalAlpha=.20;const lw=g.measureText(e.p+'  ').width;
    for(let l=0;l<2;l++)for(let m=-1;m<4;m++)g.strokeText(e.p,x0-1000+m*lw+((l?1:-1)*T*70)%lw,l?1180:520);g.globalAlpha=1;
    g.fillStyle=e.c;g.globalAlpha=.9;g.beginPath();g.arc(x0,850,400*ap,0,7);g.fill();g.globalAlpha=1;g.strokeStyle=C.cr;g.lineWidth=12;g.setLineDash([26,20]);g.lineDashOffset=-T*60;g.beginPath();g.arc(x0,850,440*ap,0,7);g.stroke();g.setLineDash([]);
    g.restore()});
  EST.forEach((e,i)=>{const x0=i*L*1.12-X*1.12+540;if(x0<-1100||x0>2200)return;const u=t-e.a,ap=i?1:bk(pr(t,10.55,11.05)),q=i===2?caindo:0;
    recorte(e.k,x0,850+Math.sin(T*2.3+i)*12+q*1150,e.w*(1-.25*q),mix(-.07,.06,cl(u/1.9))+q*.25,ap*(1+.05*cl(u/1.9)));
    const p1=pr(t,e.a+.32,e.a+.6),p2=pr(t,e.a+.42,e.a+.75),s=1-pr(t,15.6,15.8);
    if(p1>0&&s>0)em(x0-300,1112,-.09,bk(p1)*s,()=>{g.font=`400 ${cabe(V.desfile_selo,96,200)}px An`;g.textAlign='center';g.textBaseline='middle';sombra(16,8);g.fillStyle=e.f===C.rd?C.am:C.rd;g.fillRect(-120,-66,240,132);semS();g.fillStyle=e.f===C.rd?C.ink:C.cr;g.fillText(V.desfile_selo,0,4)});
    if(p2>0&&s>0){const px=cabe(e.p,e.p.length<6?330:290,920);em(x0,1345,-.03,bk(p2)*s,()=>{g.font=`400 ${px}px An`;g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';g.lineWidth=30;g.strokeStyle=C.ink;g.strokeText(e.p,0,0);g.fillStyle=e.t===C.ink?C.cr:e.t===C.rd?C.am:C.cr;g.fillText(e.p,0,0)})}});
  g.fillStyle='rgba(40,4,14,.25)';cabecas(X*1.35,T,2170,1,C.multi);
}
const BAU=(x,y,w,r=0)=>em(x,y,r,1,()=>{g.fillStyle='#1b1220';g.beginPath();g.roundRect(-w/2,-w/2,w,w,w*.075);g.fill();g.strokeStyle='#4a3a55';g.lineWidth=w*.012;g.beginPath();g.roundRect(-w*.465,-w*.465,w*.93,w*.93,w*.055);g.stroke();g.drawImage(I.logo,-w*.38,-w*.38,w*.76,w*.76)});
function entrega(t,T){ // baú sobe, engole o burger, enche a tela; recua e já está na moto
  const sobe=bk(pr(t,15.6,16)),enche=inn(pr(t,16.1,16.42)),volta=io(pr(t,16.5,17.35)),entra=inn(pr(t,20.55,21.05));
  if(t<16.45){const w=mix(860,2500,enche);BAU(540,mix(mix(2500,1420,sobe),960,enche),w,(1-sobe)*.3);return}
  const v=850,fre=pr(t,19.9,20.6),X=v*(Math.min(t,19.9)-16.4)+v*.7*(1-Math.pow(1-fre,2))*.5,vel=1-fre,q=Math.floor(T*12);
  // rua
  const ceu=g.createRadialGradient(540,900,0,540,900,1300);ceu.addColorStop(0,CEU[0]);ceu.addColorStop(.45,CEU[1]);ceu.addColorStop(1,CEU[2]);g.fillStyle=ceu;g.fillRect(0,0,W,H);raios(540,980,CEU[3],T*.08);
  const predios=(par,base,cor,jan,hm,lw,s)=>{const o=X*par,i0=Math.floor((-o-lw)/lw);for(let i=i0;i<i0+1500/lw+2;i++){const h=hm*(.5+rd(i*3+s)*.6),x=i*lw+o,w=lw*(.82+rd(i+s)*.16);g.fillStyle=cor;g.fillRect(x,base-h,w,h);if(rd(i+s+9)>.6)g.fillRect(x+w*.4,base-h-50,8,50);if(rd(i+s+4)>.7)g.fillRect(x+w*.15,base-h-36,w*.3,36);
    g.fillStyle=jan;for(let a=0;a<4;a++)for(let b=0;b<h/62-1;b++)if(rd(i*31+a*7+b*13)>.35)g.fillRect(x+w*(.12+a*.21),base-h+26+b*62,w*.12,30)}};
  predios(.12,1210,'#c79a72','#e8c48c',620,190,1);predios(.3,1230,'#4b3350','#f3b545',430,250,40);
  {const o=X*.62,p=620,i0=Math.floor((-o-500)/p);for(let i=i0;i<i0+5;i++){const w=430,h=w*I.arvore.naturalHeight/I.arvore.naturalWidth;g.drawImage(I.arvore,i*p+o,1262-h,w,h)}}
  g.fillStyle='#e9cf9c';g.fillRect(0,1240,W,60);g.fillStyle='#38283f';g.fillRect(0,1296,W,330);g.fillStyle='#fff2d2';g.fillRect(0,1296,W,8);
  {const p=330,o=(X*1)%p;for(let i=-1;i<5;i++)g.fillRect(i*p+o,1520,190,18)}g.fillStyle='#d9b98a';g.fillRect(0,1626,W,300);
  // moto (o baú é o centro do zoom)
  const s1=MOTO?930/1174:1.55,s0=2500/385,sc=Math.exp(mix(Math.log(s0),Math.log(s1),volta))*Math.exp(entra*Math.log(s0/s1)),mxf=560+Math.sin(T*1.7)*26,bxF=MOTO?mxf+(978-587)*s1:mxf-20,byF=MOTO?1520-(1042-356)*s1+(rd(q)-.5)*8*vel:1130-Math.abs(Math.sin(T*5.2))*90*vel;
  const k=Math.max(1-volta,entra),bx=mix(bxF,540,k),by=mix(byF,960,k),inc=-.03*Math.sin(Math.PI*pr(t,16.6,17.8))+.05*Math.sin(Math.PI*fre);
  if(MOTO&&volta>.9&&vel>.05)for(let i=0;i<6;i++){const f=((T*1.6+i/6)%1);g.globalAlpha=(1-f)*.75*vel;g.fillStyle=C.cr;g.beginPath();g.arc(mxf+430+f*420,1430-f*90+Math.sin(i*5)*18,18+f*56,0,7);g.fill();g.globalAlpha=1}
  g.fillStyle='rgba(20,8,26,.45)';g.beginPath();if(MOTO)g.ellipse(bx+(587-978)*sc,by+(1040-356)*sc,540*sc,26*sc,0,0,7);else g.ellipse(bx,mix(1450,by+200*sc,k),190*sc,20*sc,0,0,7);g.fill();
  if(MOTO)em(bx,by,inc,sc,()=>{g.drawImage(I.moto,-978,-356)});BAU(bx,by,392*sc,inc);
  if(vel>.1&&volta>.8){g.strokeStyle='rgba(255,242,210,.75)';g.lineWidth=7;for(let i=0;i<9;i++){const x=((rd(i)*1700+T*2300)%1900)-400,y=860+rd(i+20)*560;g.beginPath();g.moveTo(x,y);g.lineTo(x+120+rd(i+4)*170,y);g.stroke()}}
  // gente na calçada torcendo
  if(entra<.6){g.globalAlpha=cl(volta*2-1)*(1-cl(entra*2.5));cabecas(-X*1.25,T,2030,.92,C.multi);g.globalAlpha=1;
   [[900,[V.torcida[0]],'s0',C.cr,C.ink],[2100,[V.torcida[1]],'s1',C.am,C.ink],[3350,[V.torcida[2]],'s0',C.rd,C.cr]].forEach(([x,l,p,f,tx],i)=>{const xx=X*1.25-x;if(xx<-500||xx>1600||entra>.2)return;const im=I[p],w=420,h=w*im.naturalHeight/im.naturalWidth,pu=Math.abs(Math.sin(T*6.5+i))*30;em(xx,2030-h-60-pu,Math.sin(q*.7+i)*.05,1,()=>placa(l[0].length>8?620:480,190,l,{px:112,f,t:tx,cabo:240}));g.drawImage(im,xx-w/2,2030-h-pu,w,h)})}
  // frases
  const tira=(a,b,l,y,f,tx,r,px)=>{const p=pr(t,a,a+.35),s=pr(t,b,b+.25);if(p<=0||s>=1)return;em(mix(1700,540,bk(p))-inn(s)*1500,y,r+(1-p)*.3,1,()=>{px=cabe(l,px,880);const w=g.measureText(l).width*(px<150?px/150:1)+90;placa(w,px*1.42,[l],{px,f,t:tx,semcabo:1})})};
  tira(17.0,18.55,V.entrega[0],392,C.cr,C.ink,-.04,150);tira(17.18,18.6,V.entrega[1],582,C.rd,C.cr,.02,150);tira(18.75,20.45,V.entrega[2],392,C.ink,C.am,.03,150);tira(18.93,20.5,V.entrega[3],582,C.rd,C.cr,-.04,150);
}
function combo(t,T){
  g.fillStyle='#1b1220';g.fillRect(0,0,W,H);raios(540,1000,'rgba(255,178,28,.13)',T*.13);const cir=bk(pr(t,21.05,21.5));g.fillStyle=C.am;g.beginPath();g.arc(540,1080,430*cir,0,7);g.fill();
  const lg=1-pr(t,21.0,21.25);if(lg>0){g.globalAlpha=lg;BAU(540,960,2500);g.globalAlpha=1}
  const z=1+.05*pr(t,21,24.1),P=(a)=>bk(pr(t,a,a+.5)),f=(n,a,x,y,w,r)=>{const p=P(a);if(p>0)recorte(n,mix(540,x,p),mix(1080,y,p)+Math.sin(T*1.9+a)*8,w,r+(1-p)*1.6+Math.sin(T*1.2+a)*.012,cl(p,0,1.2))};
  g.save();g.translate(540,1080);g.scale(z,z);g.translate(-540,-1080);
  for(let i=V.combo.length-1;i>=0;i--){const e=V.combo[i];f('cb'+i,[21.05,21.16,21.3][i],e.x,e.y,e.w,e.r||0)}g.restore();
  const L=a=>pr(t,a,a+.3);V.combo_etiquetas.forEach((e,i)=>etiqueta(e.x,e.y,e.txt,L(22+i*.17),e.x<440?-1:1,e.alvo,COR(e.cor,C.cr),e.cor==='rd'?C.cr:C.ink));
  {const fr=V.combo_titulo,pal=fr.split(' '),px=cabe(fr,172,960);g.font=`400 ${px}px An`;const x0=540-g.measureText(fr).width/2;pal.forEach((s,i)=>{const a=21.45+i*.11,p=pr(t,a,a+.32);if(p<=0)return;g.font=`400 ${px}px An`;const x=x0+g.measureText(pal.slice(0,i).join(' ')+(i?' ':'')).width;em(x,410+(1-out(p))*150,(1-bk(p))*.25,1,()=>{g.textBaseline='middle';g.textAlign='left';g.globalAlpha=cl(p*3);sombra(16,9);g.fillStyle=i===pal.length-1?C.am:C.cr;g.fillText(s,0,0);semS();g.globalAlpha=1})})}
  const ir=inn(pr(t,23.62,24.0));if(ir>0){g.fillStyle=C.rd;g.beginPath();g.arc(540,1080,1600*ir,0,7);g.fill()}
}
const MAPA=[[0,0],[1.95,1.4],[4.7,3.75],[7,5.75],[9.7,8.12],[10.5,9.0]];
const curva=t=>{for(let i=1;i<MAPA.length;i++)if(t<=MAPA[i][0]){const [a,b]=[MAPA[i-1],MAPA[i]];return mix(a[1],b[1],(t-a[0])/(b[0]-a[0]))}return 9};
let ultimo=0,prontas=false;
function render(t0){ultimo=t0;if(!prontas)return;
  const R=PASSO?(t0<10.5||t0>28.9?PASSO:t0<24.05?PASSO*.8:0):0,T=R?Math.floor(t0/R+1e-4)*R:t0,u=T-15;
  g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;semS();g.imageSmoothingQuality='high';
  // cartaz passa na frente e revela o primeiro quadro (emenda do loop)
  const vi=pr(u,13.9,14.25),vo=pr(u,14.62,14.9);
  if(u>=14.4){mundo(u-15,u-15);hud(1)}else if(T<10.5){const k=curva(T);mundo(k,T);primeiro(k,T);hud(1-pr(k,8.2,8.5))}
  else if(T<16.45){desfile(T,T);if(T>15.6)entrega(T,T)}else if(T<21.05)entrega(T,T);else if(T<24.05)combo(T,T);else fim(u);
  if(T>=10.5&&T<24.05)hud(pr(T,10.9,11.2)*Math.max(1-pr(T,15.9,16.1),pr(T,17.1,17.4)*(1-pr(T,20.4,20.6)),pr(T,21.3,21.5)*(1-pr(T,23.6,23.8))));
  if(vi>0&&u<15)em(540,mix(mix(3300,960,io(vi)),-1650,inn(vo)),-.09,1,()=>placa(1500,2300,V.loop,{px:205,semcabo:1,f:C.am}));
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,cv);gl.uniform1f(uq,Math.floor(t0*12));gl.uniform1f(uk,T>24&&u<13.9?.6:.9);gl.drawArrays(gl.TRIANGLES,0,3);
}
const relogio={_t:0,get t(){return this._t},set t(v){this._t=v;render(v)}};
const tl=gsap.timeline({paused:true});tl.fromTo(relogio,{t:0},{t:DUR,duration:DUR,ease:'none',immediateRender:false},0);
window.__timelines=window.__timelines||{};window.__timelines.main=tl;
const pronto=Promise.all(espera).then(()=>{prontas=[...document.querySelectorAll('#kit img')].every(i=>I[i.dataset.kit]);render(ultimo)});
(window.__hf=window.__hf||{}).buildReady=Object.assign(window.__hf.buildReady||{},{colagem:pronto});
