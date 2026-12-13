const test=require('node:test');
const assert=require('node:assert/strict');
const {bins,sectors}=require('./bobigny');
test('code, numéro et coordonnées indispensables',()=>{
 for(const a of [{},{code:'93008',number:'1',street:'test'},{code:'93008',number:'1',street:'test',coords:[0,0]}])assert.deepEqual(bins(a),[]);
});
test('secteurs et garde-fous du plan 2026',()=>{
 let n=0;
 for(let i=0;i<60;i++){
 const a={code:'93008',number:'1',street:'test',coords:[2.411+.001*i,48.91]};
 if(!sectors(a))continue;
 const rows=bins(a);n++;
 assert.ok(rows.every(b=>b.estimated&&b.dates.every(d=>/^2026-/.test(d))));
 assert.ok(rows[0].dates.includes('2026-12-14'));
 assert.equal(require('./collectionStatus').collectionStatus({address:a,bins:rows},new Date('2026-12-13T10:00:00Z')).kind,'estimated');
 }
 assert.ok(n>20);
});
