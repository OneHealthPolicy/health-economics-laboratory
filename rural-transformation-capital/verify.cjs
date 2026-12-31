const fs=require('node:fs')
const src=fs.readFileSync(__dirname+'/index.html','utf8').split('<script>')[1].split('const loops')[0]
const {run,defaults}=Function(src+';return {run,defaults}')()
console.log((()=>{let n=0;for(let weight of [0,60,100])for(let adv of [0,50,100])for(let lag of [0,1,3,6])for(let b of [0,24,29,100])for(let front of [0,25,100]){
 let r=run({...defaults,weight,adv,lag,b,front});n++
 if(r.rows.some(v=>v[8]<0||v[8]>v[10]+1e-6)||r.annual.some(y=>Math.abs(y.award[0]+y.award[1]-4000)>1e-6||y.spent.some((x,i)=>x>y.award[i]+1e-6||x<0))||r.sites.some((s,i)=>Math.abs(s.sum-s.ar-r.rows.filter((_,j)=>j%2===i).reduce((t,v)=>t+v[6]+v[7],0))>1e-5)||((lag===0||adv===100)&&Math.abs(r.sites[1].sum-10000)>1e-6))throw Error('failed')
 }return n})())