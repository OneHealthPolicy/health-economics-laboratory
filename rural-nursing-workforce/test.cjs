const fs=require('fs'), assert=require('assert'),vm=require('vm'),path=require('path');
const html=fs.readFileSync(path.join(__dirname,'index.html'),'utf8');
const defs=html.slice(html.indexOf('const defs='),html.indexOf('let p=Object.fromEntries'));
const code=html.slice(html.indexOf('const colors='),html.indexOf('function plot('));
const ctx=vm.createContext({});
vm.runInContext(defs+'let p=Object.fromEntries(defs.map(x=>[x[0],x[4]]));'+code+';globalThis.simulate=simulate;globalThis.set=(o)=>Object.assign(p,o);globalThis.params=p;',ctx);
const modes=['base','adn','combined'];
const a=modes.map(m=>ctx.simulate(m));
assert.strictEqual(a[0].at(-1).perm.toFixed(2),'47.22');
assert.strictEqual(a[1].at(-1).perm.toFixed(2),'114.99');
assert.strictEqual(a[2].at(-1).perm.toFixed(2),'134.84');
assert.strictEqual(a[2].at(-1).cost.toFixed(2),'126691073.33');
assert.strictEqual(a[1][2].graduates,0);
assert.strictEqual(a[2][2].localHires,0);
assert(a[1][3].graduates>0);
assert(a[2][1].perm>a[0][1].perm);
let count=0;for(let need of [50,90,140])for(let n0 of [40,70,120])for(let t0 of [0,18,35])for(let intake of [0,24,60])for(let finish of [40,75,95])for(let turn of [3,10,22]){ctx.set({need,n0,t0,intake,finish,turn});for(let m of modes){let s=ctx.simulate(m);assert(s.length===ctx.params.years+1);s.forEach((v,i)=>{for(let k of ['perm','travel','gap','cost','students','graduates','localHires'])assert(Number.isFinite(v[k])&&v[k]>=0,k);assert(v.travel<=35);assert(v.localHires<=v.graduates+1e-8);const d=need*Math.pow(1+ctx.params.growth/100,v.year);assert(Math.abs(v.gap-Math.max(0,d-v.perm-v.travel))<1e-8);if(i){assert(v.cost>=s[i-1].cost);assert(v.graduates>=s[i-1].graduates);}});if(m==='base')assert(s.every(v=>v.students===0&&v.graduates===0));count++}}
ctx.set({need:90,n0:70,t0:18,intake:0,reduce:0,turn:10,finish:75});let z=modes.map(m=>ctx.simulate(m));assert(z[0].every((v,i)=>v.perm===z[1][i].perm&&v.travel===z[2][i].travel));
console.log('Passed baseline regression, cohort delay, retention response, no-training equivalence and '+count+' scenario-grid invariant runs.');
