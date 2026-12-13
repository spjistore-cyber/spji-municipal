const test=require('node:test');
const assert=require('node:assert/strict');
const {zone,matches,valid}=require('./online');
const c=require('./catalogue.json');
const a={code:'92040',street:'Rue Exemple',coords:[0,0]};
const line={code_insee:a.code,localisation:a.street,type_sta:'Payant',geo_shape:{geometry:{type:'LineString',coordinates:[[0,0],[1,1]]}}};
test('catalogue limité aux identifiants de données',()=>{
 assert.ok(valid(c));
 for(const rues of ['https://example.com','../','file?'])assert.ok(!valid({...c,rues}));
});
test('zone de rue exige un tronçon proche, un code et un libellé concordants',()=>{
 assert.equal(zone([line],a),'Payant');
 for(const patch of [{code:'92041'},{street:'Rue Autre'},{coords:[0,1]}])assert.equal(zone([line],{...a,...patch}),null);
 assert.equal(zone([line,{...line,type_sta:'Gratuit réglementé'}],a),null);
});
test('aucune préférence arbitraire entre deux secteurs',()=>{
 const r={code_insee:a.code,secteur:'Lundi',geo_shape:{type:'Polygon',coordinates:[[[-1,-1],[1,-1],[1,1],[-1,1],[-1,-1]]]}};
 assert.equal(matches([r],a),'Lundi');
 assert.equal(matches([r,{...r,secteur:'Mardi'}],a),null);
});
test('les ressources publiques intercommunales passent par le contrôle exact de rue',async()=>{
 const fetcher=async url=>{
 let j;
 if(url.includes('/communes/'))j={code:'97411',codeEpci:'123456789'};
 else if(url.includes('/epcis/'))j={nom:'CA Test',code:'123456789'};
 else if(url.includes('tabular-api'))j={data:[{code_insee:'97411',rue:a.street,numero:'8',type_bac:'Tri',date_collecte:'2027-01-03'}]};
 else if(url.includes('datasets/?'))j={data:url.includes('Test')?[{id:'a'.repeat(24),organization:{name:'CA Test',badges:[{kind:'public-service'}]},resources:[{id:'test',format:'csv',url:'https://example.org/t.csv'}]}]:[]};
 else throw Error('offline');
 return {ok:true,json:async()=>j};
 };
 const lookup=require('./municipal').lookup;
 for(const number of ['8','9']){
 const r=await lookup({...a,code:'97411',city:'Ville',number},fetcher);
 assert.equal(r.bins.length,number==='8'?1:0);
 }
});
test('Cœur de France ignore les zones multiples et ne crée pas de date à partir de la fréquence',async()=>{
 const row={code_com:'18013',zone:'commune',jour_ramassage_verre:'vendredi',freq_ramassage_verre:'bimestriel'};
 for(const rows of [[row],[row,row],[{...row,zone:'secteur'}]]){
  const out={links:[],bins:[]};
  await require('./online').coeur({code:row.code_com},async()=>({ok:true,json:()=>rows}),out);
  assert.equal(out.links.length,rows.length===1&&rows[0]===row?1:0);
  assert.equal(out.bins.length,0);
 }
});
