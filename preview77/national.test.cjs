const test=require('node:test'),assert=require('node:assert/strict');
const {national,summary,nantes,records}=require('./national');
const {sectors,calendar,segment}=require('./territories');
const a={code:'49007',street:'Rue Exemple',number:'9'};
const r={codinsee:a.code,typvoie:'RUE',libvoie:'EXEMPLE',icote:'I',cat_secteur:'OM',num_debut:'1',num_fin:'13',id_secteur:'123'};
test('Goussainville conserve son moteur',async()=>{
 let calls=0;await national({code:'95280'},()=>calls++);assert.equal(calls,0);
});
test('parité, limites, suffixe, doublon et observation',()=>{
 assert.deepEqual(sectors([r],a),[r]);
 for(const number of ['2','15','9 bis',''])assert.deepEqual(sectors([r],{...a,number}),[]);
 for(const rows of [[r,r],[{...r,observation:'exception'}],[{...r,codinsee:'49008'}]])assert.deepEqual(sectors(rows,a),[]);
});
test('secteur et date valides obligatoires',()=>{
 for(const date_collecte of ['2027-02-29','2027-13-01',''])assert.equal(calendar([{...r,date_collecte}],r),null);
 assert.equal(calendar([{...r,date_collecte:'2027-01-01',id_secteur:'999'}],r),null);
});
test('un tronçon contradictoire ou éloigné ne fournit aucun jour',()=>{
 const row={libelle_voie:a.street,geo_shape:{geometry:{type:'MultiLineString',coordinates:[[[0,0],[1,0]]]}},infobulle_pdi:'Jeudi'};
 assert.equal(segment([row],{...a,xy:[0,1]}),null);
 assert.equal(segment([row,{...row,infobulle_pdi:'Lundi'}],{...a,xy:[0,0]}),null);
});
test('Nantes ignore les exceptions et les homonymes',()=>{
 const row={libelle:a.street,commune:'Nantes',type_collecte:'unique',mode_collecte:'bacs',prestation_collecte:'bacs bleus et bacs jaunes',bleu_jour_collecte:'lundi'};
 assert.equal(nantes([row],a).length,1);
 assert.deepEqual(nantes([row,row],a),[]);
 assert.deepEqual(nantes([{...row,obs_quartier:'limite'}],a),[]);
 assert.equal(summary({datasets:[{title:'non validé'}]}),'');
});
test('refus des réponses partielles',async()=>{
 await assert.rejects(records(async()=>({ok:true,json:()=>({results:[],total_count:1})}),'example.org','ds','x'));
});
test('référentiel national incluant Corse et Réunion',async()=>{
 for(const code of ['2A004','97411','97416','75056']){
 const f=async url=>({ok:true,json:()=>url.includes('/communes/')?{code,codeEpci:'123456789'}:url.includes('/epcis/')?{code:'123456789',nom:'Test'}:{data:[]}});
 const result=await national({code},f);assert.equal(result.authority.name,'Test');assert.equal(result.bins.length,0);assert.equal(result.zone,null);
 }
});
test('une publication actualisée remplace les anciennes dates du flux',()=>{
 const {merge}=require('./sync');
 const b={id:'auto:alm:OM',name:'Ordures ménagères',automatic:true,dates:['2027-01-01']};
 const d=merge({address:a,bins:[b]},{bins:[{...b,dates:['2027-01-02']}],parking:'unknown'});
 assert.deepEqual(d.bins[0].dates,['2027-01-02']);
});
test('CIVIS distingue rue entière, numéro, ambiguïté et domaine',()=>{
 const {select,link}=require('./civis');
 const row={numero:'0',id_abonne:1},n={numero:'4',id_abonne:2};
 assert.equal(select([row],'5'),1);
 assert.equal(select([row,n],'5'),null);
 assert.equal(select([row,n],'4'),2);
 assert.equal(select([n,n],'4'),null);
 assert.equal(link({datasets:[{civis:true,url:'https://example.org/a.pdf'}]}),undefined);
});
test('lookup et merge conservent les jours habituels malgré la panne des autres sources',async()=>{
 const address={street:'Rue Exemple',city:'Nantes',code:'44109',number:'9'};
 const row={commune:'Nantes',libelle:address.street,type_collecte:'unique',mode_collecte:'bacs',prestation_collecte:'bacs bleus et bacs jaunes',bleu_jour_collecte:'lundi'};
 const fetcher=async url=>{
  if(!url.includes('jours-collectes-dechets-nantes'))throw Error('offline');
  return {ok:true,json:async()=>({total_count:1,results:[row]})};
 };
 const {lookup,merge}=require('./sync');
 const d=merge({address,bins:[]},await lookup(address,fetcher));
 assert.match(summary(d),/lundi/);
 assert.equal(d.bins.length,0);
 assert.equal(d.parking,false);
});
