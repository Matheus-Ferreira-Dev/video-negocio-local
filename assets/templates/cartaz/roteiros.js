// Um roteiro por cliente. Coordenadas a partir do centro (x -540..540, y -900..1000). i:'@nome' = props/, senão clientes/<slug>/.
// tr = transição de ENTRADA da cena: banda | chicote v:[x,y] | iris | diagonal | zoom | giro | vaza | sobe
// Campos de cena: linhas, parede {t,c}, cartaz {t}, selo {g,p,volta}, tarja {t}, placa {t}, chao {c,y}, macro {z,d}, fila, halo. Ver SKILL.md, seção "cartaz".
export const MARCA_DAGUA='SUA MARCA'; // nome que aparece na prévia
const L=(s,w,o={})=>({s,w:w.map(a=>typeof a=='string'?{t:a}:{t:a[0],...a[1]}),...o});
const par=(t,bg,c,o,ex={})=>({dur:.95,bg,parede:{t,c},props:[{x:0,y:20,z:1.05,vy:0,sai:1,in:'gira',at:0,h:700,...o}],...ex});
const F=(i,x,y,h,r=0,z=1)=>({i,x,y,h,r,z,in:'fixo',at:-1,vy:0});
// mensagens: '>' = cliente, '<' = loja
const cel=(nome,hora,m,o={})=>({nome,avatar:'avatar.png',hora,msg:m.map((t,i)=>({out:t[0]=='>',txt:t.slice(1),at:[.75,1.95,2.45,3.2][i],hora})),lido:1.1,dig:[1.3,1.95],fecha:4.2,recua:4.8,...o});
const fim=(bg,halo,c,cta)=>({dur:7.9,bg,tr:{t:'sobe',d:.5},halo:{x:0,y:-300,r:900,c:halo},cel:c,cta});
const caixa=(t,c,s=150)=>L(s,[[t,{c}]],{f:'a',max:960});
export const ROTEIROS={
exemplo:{slug:'exemplo',onde:'Seu Bairro, Sua Cidade',cores:{claro:'#fdf1dc',escuro:'#140b06',marca:'#ef6a1a',destaque:'#ff9a2e',tinta:'#1b0f08',branco:'#fff4e2'},cenas:[
 {dur:1.15,bg:'marca',cam:{r0:-.07,r1:.03,z1:1.12},linhas:[L(120,['bateu a'],{dx:-150,gap:40}),L(290,[['FOME',{in:'bate',contorno:'claro'}]])],passo:.2},
 {dur:1.3,bg:'claro',tr:{t:'banda',d:.5},cam:{r0:.05,r1:-.02},linhas:[L(120,['e lanchinho'],{dx:-140}),L(210,[['não resolve.',{in:'letras'}]])],passo:.24},
 {dur:2.55,bg:'escuro',tr:{t:'iris',d:.45},halo:{x:0,y:40,r:860,c:'#ef6a1a'},cam:{z1:1.05},props:[{i:'classico',x:0,y:60,h:640,vy:0,at:.1,camadas:{cortes:[.42,.70],abre:210,fecha:1.85,rot:[{t:'alface e tomate',y:.5,k:1,l:1},{t:'queijo',y:.6,k:1,l:-1},{t:'carne na brasa',y:.68,k:1,l:1}]}}],tarja:{t:'O CLÁSSICO',y:-690,c:'#ef6a1a',f:'#fff4e2',r:-.03,s:84,at:.35}},
 par('CLÁSSICO','#ff9a2e','#d9500c',{i:'classico',r:-6},{tr:{t:'vaza',d:.5}}),
 par('DUPLO','#8d2b12','#c64a1d',{i:'duplo',r:7,h:800,in:'giraB',sai:-1}),
 par('BATATA','#f6d9a4','#d98a2b',{i:'batata',r:-4,h:760}),
 {dur:2.2,bg:'marca',tr:{t:'chicote',v:[1,0],d:.45},cartaz:{t:'BURGER',max:430,y:-20},props:[{i:'duplo',x:-150,y:-50,h:660,r:-9,at:.15},{i:'batata',x:230,y:380,h:520,r:8,at:.3,z:1.12}],selo:{g:'100%',p:'NA BRASA',volta:'BURGER EXEMPLO • SUA CIDADE • ',x:-310,y:500,fc:'#e35f12',gs:.5},tarja:{t:'FEITO NA HORA',y:-690,c:'#1b0f08',f:'#ffc98a',r:-.03}},
 {dur:2.2,bg:'escuro',tr:{t:'zoom',d:.45},macro:{z:3,d:1,y:40},cam:{z1:1.05},halo:{x:0,y:0,r:820,c:'#ef6a1a'},fixas:1,y:620,ini:.95,linhas:[caixa('PEDE NO','tinta',165),caixa('DELIVERY!','tinta',165)],passo:.2,props:[F('batata',-330,-150,400,-6,.9),F('duplo',340,-150,460,6,.9),F('classico',0,110,560,0,1.05)],chao:{c:'destaque',y:1310,at:.5},placa:{t:'CHEGA MAIS',y:160}},
 fim('escuro','#ef6a1a',cel('Burger Exemplo','19:12',['>Oi! Tão entregando hoje?','<Tamo sim! 🍔','<Qual vai ser?','>Manda um Clássico!']),{marca:'Burger Exemplo',frase:'pra fome de verdade',numero:'(00) 00000-0000',botao:'Pedir no WhatsApp',local:'Seu Bairro · Sua Cidade'})]}
};
