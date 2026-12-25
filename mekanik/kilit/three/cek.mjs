// node cek.mjs <served dir> <out.mp4|out.png> <width> <seconds> [still time]   frames -> ffmpeg
import http from 'http'; import fs from 'fs'; import path from 'path'; import {spawn} from 'child_process'; import {createRequire} from 'module';
const {chromium}=createRequire('/')('playwright'); const [dir,out,w,sec,st]=process.argv.slice(2), here=path.dirname(new URL(import.meta.url).pathname);
const srv=http.createServer((q,r)=>{const u=q.url.split('?')[0]; const f=u==='/'?here+'/index.html':path.join(dir,path.normalize(u)); fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'content-type':f.endsWith('.html')?'text/html':f.endsWith('.js')?'text/javascript':'application/octet-stream'}); r.end(d)})}).listen(0);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}), p=await b.newPage({viewport:{width:1100,height:1960}});
p.on('console',m=>console.log('sayfa:',m.text().slice(0,200))); p.on('pageerror',e=>console.log('HATA',e.message));
await p.goto(`http://localhost:${srv.address().port}/?w=${w}`); await p.waitForFunction('window.hazir',null,{timeout:60000});
const al=async t=>Buffer.from(await p.evaluate(t=>{kare(t);return document.querySelector('canvas').toDataURL('image/jpeg',.95).split(',')[1]},t),'base64');
if(st!==undefined){const a=Date.now(); fs.writeFileSync(out,await al(+st)); console.log('kare ms',Date.now()-a)}
else{const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-r','30','-c:v','mjpeg','-i','-','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p',out],{stdio:['pipe','inherit','inherit']}); const n=sec*30,a=Date.now();
 for(let i=0;i<n;i++){const d=await al(i/30); if(!ff.stdin.write(d))await new Promise(r=>ff.stdin.once('drain',r))} ff.stdin.end(); await new Promise(r=>ff.on('close',r)); console.log('kare basina ms',Math.round((Date.now()-a)/n))}
await b.close(); srv.close();
