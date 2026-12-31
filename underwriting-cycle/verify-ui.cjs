const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict');const html=fs.readFileSync(__dirname+'/index.html','utf8');const elements={};
for(const match of html.matchAll(/<([a-z0-9]+)\b([^>]*\bid="([^"]+)"[^>]*)>/g)){const attrs=match[2],id=match[3],classes=new Set((attrs.match(/class="([^"]+)"/)?.[1]||'').split(' '));elements[id]={value:attrs.match(/value="([^"]*)"/)?.[1]||'',checked:attrs.includes('checked'),innerHTML:'',textContent:'',disabled:attrs.includes('disabled'),classList:{toggle(c,on){on?classes.add(c):classes.delete(c)},contains(c){return classes.has(c)}},selectedOptions:[{textContent:'Test prediction'}],addEventListener(){},focus(){},querySelectorAll(){return []}}}
elements.renewal.value='spread';elements.forecast.value='experience';
const context=vm.createContext({document:{getElementById:id=>{assert.ok(elements[id],id);return elements[id]},createElement:()=>({click(){}})},Intl,Blob,URL,setTimeout});
for(const m of html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g))new vm.Script(m[1]).runInContext(context);
assert.ok(elements.stageTitle.textContent.includes('profit'));assert.ok(elements.charts.innerHTML.includes('<circle'));
for(let i=0;i<6;i++){elements.prediction.value='0';elements.reason.value='Test reasoning';elements.reveal.onclick();assert.equal(elements.next.disabled,false);elements.next.onclick()}
assert.equal(elements.controls.classList.contains('hidden'),false);assert.ok(elements.stageTitle.textContent.includes('Change a connection'));
elements.lag.value='0';vm.runInContext('calculate()',context);assert.equal(elements.lagOut.textContent,'0 months');
elements.reset.onclick();assert.equal(elements.lag.value,3);assert.equal(elements.renewal.value,'spread');
assert.ok(!elements.charts.innerHTML.includes('NaN'));assert.equal((elements.dataRows.innerHTML.match(/<tr>/g)||[]).length,48);
elements.back.onclick();assert.ok(elements.stageTitle.textContent.includes('surprise'));elements.explore.onclick();assert.ok(elements.stageTitle.textContent.includes('Change a connection'));
console.log('PASS: script execution, seven-step transitions, prediction gate, chart output, inspectable table, assumptions reset, back/explore navigation. DOM harness; visual rendering not tested.');
