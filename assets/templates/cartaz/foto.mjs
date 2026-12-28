// node foto.mjs <slug> <saida.jpg> <passo|t1,t2,...>  -> folha de quadros
import fs from 'fs';import {abre} from './srv.mjs';
const [,,c,out,ts]=process.argv,{p,url,fim}=await abre();await p.goto(url+'index.html?c='+c);await p.waitForFunction('window.ok',null,{timeout:60000});
const d=await p.evaluate(async([ts])=>{const L=ts.includes(',')?ts.split(',').map(Number):Array.from({length:Math.floor(DUR/ts)},(_,i)=>i*ts),n=L.length>12?10:6,w=n==10?200:330,h=w*16/9,k=document.createElement('canvas');k.width=n*w;k.height=Math.ceil(L.length/n)*h;const x=k.getContext('2d');L.forEach((t,i)=>{draw(t);x.drawImage(c,i%n*w,(i/n|0)*h,w-3,h-3);x.fillStyle='#000';x.fillRect(i%n*w,(i/n|0)*h,42,16);x.fillStyle='#ff0';x.font='13px sans-serif';x.fillText(t.toFixed(2),i%n*w+3,(i/n|0)*h+12)});return [DUR,k.toDataURL('image/jpeg',.9)]},[ts]);
console.log(c,'dur',d[0].toFixed(2));fs.writeFileSync(out,Buffer.from(d[1].split(',')[1],'base64'));await fim();
