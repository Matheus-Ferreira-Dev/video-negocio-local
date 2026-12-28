// servidor estático + navegador; usado por props.mjs, foto.mjs e render.mjs
import http from 'http';import fs from 'fs';import path from 'path';import {fileURLToPath} from 'url';import {chromium} from 'playwright';
export const RAIZ=path.dirname(fileURLToPath(import.meta.url));
const T={'.html':'text/html; charset=utf-8','.js':'text/javascript','.json':'application/json','.png':'image/png','.jpg':'image/jpeg','.woff2':'font/woff2','.glb':'model/gltf-binary'};
export async function abre(w=1080,h=1920){
 const s=http.createServer((q,r)=>{const f=path.join(RAIZ,decodeURIComponent(q.url.split('?')[0]));if(!f.startsWith(RAIZ)||!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)});
 await new Promise(r=>s.listen(0,'127.0.0.1',r));const url=`http://127.0.0.1:${s.address().port}/`;
 const b=await chromium.launch({channel:'chrome',headless:true,args:[...(process.platform=='win32'?['--use-angle=d3d11']:[]),'--enable-gpu','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:w,height:h}});p.on('pageerror',e=>console.log('ERRO',e.message));p.on('console',m=>m.type()=='error'&&console.log('console',m.text()));
 return {p,url,fim:async()=>{await b.close();s.close()}};
}
