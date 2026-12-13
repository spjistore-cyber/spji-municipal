const test=require('node:test')
const assert=require('node:assert/strict')
const {localBins,searchLocal,overrides}=require('./localGoussainville')
const {plan}=require('./rules')
const {collectionStatus}=require('./collectionStatus')
const data=require('./city95280.json')
for(const [number,street] of [['34','Avenue Gambetta'],['3bis','Rue Louis Blanc']]){
  test('BAN '+number+' '+street,()=>{
    const address={code:'95280',number,street}
    const bins=localBins(address)
    assert.equal(bins.length,4)
    assert.equal(bins[0].lidColor,'bleu')
    assert.ok(bins[1].dates.includes('2027-01-06'))
    assert.ok(bins[2].dates.includes('2027-01-05'))
    assert.ok(bins[3].dates.every(d=>d.startsWith('2026')))
    assert.ok(searchLocal(number+' '+street+' 95190 Goussainville').length)
    assert.ok(plan(bins,{},false,new Date('2027-01-04T12:00Z')).every(a=>a.id.includes('garden')))
    assert.equal(collectionStatus({address,bins},new Date('2027-01-04T12:00Z')).kind,'estimated')
  })
}
test('unknown address, suffixes and invalid overrides',()=>{
  assert.equal(localBins({code:'95280',number:'1',street:'Voie absente du jeu'}).length,1)
  assert.equal(localBins({code:'95585'}).length,0)
  assert.deepEqual(searchLocal('3bis Louis Blanc'),searchLocal('3 bis Louis Blanc'))
  assert.equal(overrides([{id:'x',estimated:true}],{x:{estimated:false}})[0].estimated,true)
})
test('unassigned points do not receive weekly rules',()=>{
  for(const row of data.addresses.filter(r=>r[1]<0&&r[2]<0)){
    const parts=/^(\d+) (.+)$/.exec(row[0])
    if(!parts)continue
    const result=localBins({code:'95280',number:parts[1],street:parts[2]})
    assert.ok(result.every(b=>!b.id.endsWith('household')&&!b.id.endsWith('recycling')))
  }
})
