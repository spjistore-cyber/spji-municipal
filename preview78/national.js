// Preview 77. A directory match alone never proves a collection or a parking rule.
const {norm,sectors,calendar,segment}=require('./territories');
const {contains}=require('./regional');
const hosts={angers:'data.angers.fr',toulouse:'data.toulouse-metropole.fr',nantes:'data.nantesmetropole.fr'};
const quote=s=>"'"+s.replace(/'/g,"''")+"'";
const page=(host,id)=>'https://'+host+'/explore/dataset/'+id+'/';
async function json(fetcher,url){
 const r=await fetcher(url);
 if(!r.ok)throw Error('HTTP '+r.status);
 return r.json();
}
async function records(fetcher,host,id,where){
 const url='https://'+host+'/api/explore/v2.1/catalog/datasets/'+id+'/records?limit=100&where='+encodeURIComponent(where);
 const data=await json(fetcher,url);
 if(!Array.isArray(data.results)||data.results.length!==data.total_count)throw Error('Résultat incomplet');
 return data.results;
}
async function discover(a,fetcher){
 const c=await json(fetcher,'https://geo.api.gouv.fr/communes/'+a.code+'?fields=nom,codeEpci');
 if(c.code!==a.code||!/^\d{9}$/.test(c.codeEpci))return null;
 const e=await json(fetcher,'https://geo.api.gouv.fr/epcis/'+c.codeEpci);
 if(e.code!==c.codeEpci||!e.nom)return null;
 return e;
}
async function catalog(e,topic,fetcher,out){
 const name=e.nom.replace(/^(CA|CC|CU|EPT) /,'');
 const d=await json(fetcher,'https://www.data.gouv.fr/api/1/datasets/?page_size=20&q='+encodeURIComponent(topic+' '+name));
 const found=d.data.filter(x=>x?.organization?.name&&norm(x.organization.name).includes(norm(name))&&/^[a-f0-9]{24}$/.test(x.id))
;out.publications.push(...found.filter(x=>x.organization.badges?.some(b=>b.kind==='public-service')));
 return found.map(x=>({title:x.title,url:'https://www.data.gouv.fr/datasets/'+x.id+'/'}));
}
async function angers(a,out,get){
 const ds='calendrier-tri-et-plus',source=page(hosts.angers,ds);
 const voie=a.street.trim().split(/\s+/).slice(1).join(' ').toUpperCase();
 if(!voie||!/^[\p{L}0-9 .’'-]+$/u.test(voie))return;
 const rows=await get('secteurs-de-collecte-tri-et-plus','codinsee='+quote(a.code)+' and libvoie='+quote(voie));
 await Promise.allSettled(sectors(rows,a).map(async r=>{
  const data=await get(ds,'id_secteur='+quote(r.id_secteur));
  const result=calendar(data,r);
  if(!result)return;
  const name=result.index?'Emballages et papiers':'Ordures ménagères';
  out.bins.push({id:'auto:alm:'+r.cat_secteur,name,source,color:'',automatic:true,
    sector:result.sector,dates:result.dates,exceptions:result.exceptions});
  out.links.push({title:name+' · '+result.description,url:source});
 }));
}
function nantes(rows,a){
 const found=rows.filter(r=>norm(r.commune)==='nantes'&&norm(r.libelle)===norm(a.street));
 if(found.length!==1)return [];
 const r=found[0];
 if(norm(r.type_collecte)!=='unique'||norm(r.mode_collecte)!=='bacs'||norm(r.prestation_collecte)!=='bacs bleus et bacs jaunes'||r.obs_prestation_collecte||r.obs_jour_collecte||r.obs_quartier)return [];
 return ['bleu','jaune'].flatMap(color=>{
  const day=norm(r[color+'_jour_collecte']);
  return /^(lundi|mardi|mercredi|jeudi|vendredi|samedi|dimanche)$/.test(day)?['Bac '+color+' · '+day]:[];
 });
}
const zones={49007:['angers','zone-de-stationnement-payant-angers','zone'],31555:['toulouse','reglementation_visiteurs','type'],44109:['nantes','244400404_stationnement-nantes-zones','secteur']};
async function parking(a,fetcher){
 const [city,id,key]=zones[a.code],host=hosts[city];
 const data=await json(fetcher,'https://'+host+'/api/explore/v2.1/catalog/datasets/'+id+'/exports/json');
 const matches=data.filter(r=>contains(a.coords,r.geo_shape));
 const labels=[...new Set(matches.map(r=>r[key]))];
 if(labels.length!==1||typeof labels[0]!=='string'||!labels[0].trim())return null;
 return {zones:labels,status:'informational',permission_to_park:null,updated:new Date().toISOString(),source:page(host,id)};
}
async function national(a,fetcher){
 const out={bins:[],links:[],parkingLinks:[],zone:null,publications:[]};
 if(!/^(?:\d{2}|2[AB])\d{3}$/.test(a?.code)||a.code==='95280')return out;
 const valid=Array.isArray(a.coords)&&a.coords.length===2&&a.coords.every(Number.isFinite);
 const tasks=[require('./online').online(a,fetcher,out)];
 if(a.code.startsWith('974'))tasks.push(require('./civis').resolve(a,fetcher).then(x=>{if(x)out.links.push(x)}));
 if(valid&&zones[a.code])tasks.push(parking(a,fetcher).then(z=>out.zone=z));
 if(a.code==='44109'&&a.street){
  const ds='244400404_jours-collectes-dechets-nantes';
  if(/^[\p{L}0-9 .’'-]+$/u.test(a.street))tasks.push(records(fetcher,hosts.nantes,ds,'libelle='+quote(a.street)).then(rows=>{
   for(const title of nantes(rows,a))out.links.push({habitual:true,title:'Jour habituel · '+title,url:page(hosts.nantes,ds)});
  }));
 }
 tasks.push(discover(a,fetcher).then(async e=>{
  if(!e)return;
  out.authority={name:e.nom,code:e.code};
  const jobs=[catalog(e,'collecte déchets',fetcher,out).then(x=>out.links.push(...x)),catalog(e,'stationnement',fetcher,out).then(x=>out.parkingLinks.push(...x))];
  if(e.code==='200036135'&&new Date().getFullYear()===2026)jobs.push(require('./online').coeur(a,fetcher,out));
  if(a.street&&e.code==='244900015')jobs.push(angers(a,out,(id,w)=>records(fetcher,hosts.angers,id,w)));
  if(a.street&&valid&&e.code==='243100518'){
   for(const [id,title] of [['dechets-collecte-des-ordures-menageres','Ordures ménagères'],['dechets-collecte-selective','Tri']]){
    const where="within_distance(geo_shape,geom'POINT("+a.coords.join(' ')+")',60m)";
    jobs.push(records(fetcher,hosts.toulouse,id,where).then(rows=>{
     const day=segment(rows,{...a,xy:a.coords});
     if(day)out.links.push({habitual:true,title:title+' · jour habituel · '+day,url:page(hosts.toulouse,id)});
    }));
   }
  }
  await Promise.allSettled(jobs);
 }));
 await Promise.allSettled(tasks);
 out.bins.sort((a,b)=>a.id.localeCompare(b.id));
 return out;
}
function summary(data){return require('./civis').link(data)?.title||(data.datasets||[]).filter(d=>d.habitual===true).map(d=>d.title).join('\n')}
module.exports={summary,national,nantes,discover,records};
