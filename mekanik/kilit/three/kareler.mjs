// node kareler.mjs <served dir> <out dir> <width> [t1 t2 ...]   stills (default: 60 % into every shot)
import {ac} from './sunucu.mjs'; import fs from 'fs'; const [dir,out,w,...ts]=process.argv.slice(2); const {p,al,kapat}=await ac(dir,w); let T=ts.map(Number);
if(!T.length)T=await p.evaluate(()=>shots.map((a,i)=>a+((shots[i+1]??DUR)-a)*.6)); for(const t of T)fs.writeFileSync(`${out}/${t.toFixed(2).padStart(5,'0')}.jpg`,await al(t)); console.log(T.map(x=>x.toFixed(1)).join(' '),'DUR',await p.evaluate(()=>DUR)); await kapat();
