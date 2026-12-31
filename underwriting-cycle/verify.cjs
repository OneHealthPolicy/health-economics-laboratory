const assert=require('node:assert/strict');const fs=require('fs'),vm=require('vm');const context={module:{exports:{}}};vm.runInNewContext(fs.readFileSync(__dirname+'/index.html','utf8').match(/<script id="engine">([\s\S]*?)<\/script>/)[1],context);const {simulate}=context.module.exports;
const close=(a,b)=>assert.ok(Math.abs(a-b)<1e-6,`${a} != ${b}`);
let a=simulate({shock:0});for(const r of a){close(r.profit,0);close(r.surplus,6000000);close(r.cash-r.unpaid,r.surplus)}
a=simulate();let cum=0;for(const r of a){cum+=r.profit;close(r.cash-r.unpaid,r.surplus);close(r.surplus,6000000+cum);assert.ok(r.unpaid>=0)}
close(a[6].profit,-1260000);assert.equal(a.find(r=>r.forecast>420).month,10);assert.equal(a.find(r=>r.quote>500).month,13);assert.equal(a.find(r=>r.premium>500).month,13);
for(const r of simulate({forecast:'exclude'}))close(r.premium,500);
for(const r of simulate({shock:0,discount:5}))assert.ok(r.profit<0);
const slow=simulate({lag:6}),fast=simulate({lag:0});assert.ok(fast.find(r=>r.quote>500).month<slow.find(r=>r.quote>500).month);
const jan=simulate({renewal:'january'});for(let i=1;i<48;i++)if(i%12)close(jan[i].premium,jan[i-1].premium);
console.log('PASS: baseline stability, cash/liability reconciliation, shock loss, no look-ahead, event exclusion, discount adequacy, information delay, annual rate locking.');
