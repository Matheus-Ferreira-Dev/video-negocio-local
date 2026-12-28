// node render.mjs <slug> [final]  -> renders/<slug>-previa.mp4 (com marca) ou -final.mp4 ; 60 fps, faixa de áudio muda
import {spawn} from 'child_process';import {once} from 'events';import fs from 'fs';import {abre,RAIZ} from './srv.mjs';
const [,,c,fi]=process.argv,FPS=60,out=`${RAIZ}/renders/${c}-${fi?'final':'previa'}.mp4`;fs.mkdirSync(RAIZ+'/renders',{recursive:true});
const {p,url,fim}=await abre();await p.goto(`${url}index.html?c=${c}${fi?'&marca=0':''}`);await p.waitForFunction('window.ok',null,{timeout:60000});
const N=Math.round(await p.evaluate('DUR')*FPS),t0=Date.now();
const f=spawn(process.env.FFMPEG||'ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate',''+FPS,'-i','-','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']});
for(let i=0;i<N;i+=10){const L=await p.evaluate(([a,b,F])=>{const r=[];for(let i=a;i<b;i++){draw(i/F);r.push(document.getElementById('c').toDataURL('image/jpeg',.95).slice(23))}return r},[i,Math.min(N,i+10),FPS]);for(const b of L)if(!f.stdin.write(Buffer.from(b,'base64')))await once(f.stdin,'drain')}
f.stdin.end();const [cod]=await once(f,'close');await fim();console.log(c,N,'quadros',((Date.now()-t0)/1000|0)+'s','ffmpeg',cod);process.exit(cod);
