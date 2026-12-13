const {contains}=require('./regional');
const {norm,distance}=require('./territories');
const fallback=require('./catalogue.json');
const registry='https://raw.githubusercontent.com/spjistore-cyber/spji-municipal/spji/android-collecte/preview78/catalogue.json';
const hosts={local:'https://data.seineouest.fr',paris:'https://opendata.paris.fr'};
const types={ordures:'Ordures ménagères',tri:'Tri',encombrants:'Encombrants',verre:'Verre'};
let cached;
function valid(c){
 const id=x=>typeof x==='string'&&/^[a-z0-9-]{1,100}$/.test(x);
 return c?.schema===1&&Array.isArray(c.gpso)&&c.gpso.length<=100&&c.gpso.every(x=>/^\d{5}$/.test(x))&&id(c.rues)&&id(c.paris)&&Object.keys(types).every(k=>id(c.flux?.[k]));
}
async function catalogue(fetcher){
 if(cached&&Date.now()-cached.at<3600000&&Date.now()>=cached.at)return cached.c;
 try{
  const res=await fetcher(registry);
  if(res.ok){
   const c=await res.json();
   if(valid(c)){cached={c,at:Date.now()};return c}
  }
 }catch{}
 return fallback;
}
function zone(rows,a){
 const found=rows.filter(r=>{
  if(!a.street||r.code_insee!==a.code||norm(a.street)!==norm(r.localisation))return false;
  const g=r.geo_shape?.geometry;
  const lines=g?.type==='LineString'?[g.coordinates]:g?.type==='MultiLineString'?g.coordinates:[];
  return lines.some(line=>distance(line,a.coords)<=30);
 });
 const titles=[...new Set(found.map(r=>[r.type_sta,r.type_zone].filter(Boolean).join(' · ')))];
 return titles.length===1&&titles[0]?titles[0]:null;
}
function matches(rows,a){
 const found=rows.filter(r=>r.code_insee===a.code&&contains(a.coords,r.geo_shape));
 const labels=[...new Set(found.map(r=>r.secteur))];
 return labels.length===1&&labels[0]?labels[0]:null;
}
async function online(a,fetcher,out){
 if(!/^(75|92)\d{3}$/.test(a.code)||!Array.isArray(a.coords)||a.coords.length!==2||!a.coords.every(Number.isFinite))return;
 const c=await catalogue(fetcher),paris=a.code.startsWith('75');
 if(!paris&&!c.gpso.includes(a.code))return;
 const host=paris?hosts.paris:hosts.local;
 const page=id=>host+'/explore/dataset/'+id+'/';
 const read=async(id,where)=>{
  const u=host+'/api/explore/v2.1/catalog/datasets/'+id+'/records?limit=100'+(where?'&where='+encodeURIComponent(where):'');
  const res=await fetcher(u);
  if(!res.ok)throw Error('HTTP '+res.status);
  const data=await res.json();
  if(!Array.isArray(data.results)||data.results.length!==data.total_count)throw Error('Incomplete');
  return data.results;
 };
 const filter="code_insee='"+a.code+"'";
 const jobs=paris?[]:Object.keys(types).map(async k=>{
  const id=c.flux[k],label=matches(await read(id,filter),a);
  if(label)out.links.push({habitual:true,title:types[k]+' · horaire habituel · '+label,url:page(id)});
 });
 jobs.push((async()=>{
  const id=paris?c.paris:c.rues;
  let label;
  if(paris){
   const rows=(await read(id)).filter(r=>contains(a.coords,r.geo_shape));
   if(rows.length===1&&/^[12]$/.test(rows[0].zone))label='Zone tarifaire '+rows[0].zone;
  }else{
   const point=a.coords.map(n=>n.toFixed(3)).join(' ');
   label=zone(await read(id,filter+" and within_distance(geo_shape,geom'POINT("+point+")',120m)"),a);
  }
  if(label)out.zone={status:'informational',permission_to_park:null,updated:new Date().toISOString(),zones:[label],source:page(id)};
 })());
 await Promise.allSettled(jobs);
}
module.exports={online,valid,zone,matches};

// A commune split into zones needs more evidence than the commune code.
async function coeur(a,fetcher,out){
 const base='https://opendata.cc-coeurdefrance.fr',ds='calendrier-de-collecte-des-dechets';
 const response=await fetcher(base+'/api/explore/v2.1/catalog/datasets/'+ds+'/exports/json');
 if(!response.ok)return;
 const rows=(await response.json()).filter(x=>x.code_com===a.code);
 if(rows.length!==1||rows[0].zone!=='commune')return;
 const row=rows[0];
 for(const [name,field] of [['Ordures, papiers et emballages','omr_papier_embal'],['Verre','verre']]){
  const day=row['jour_ramassage_'+field],freq=row['freq_ramassage_'+field];
  if(!/^(lundi|mardi|mercredi|jeudi|vendredi|samedi|dimanche)$/i.test(day)||!freq)continue;
  out.links.push({habitual:true,title:name+' · '+day+' · fréquence '+freq+' (publication 2026, hors reports)',url:base+'/explore/dataset/'+ds+'/'});
 }
}
module.exports.coeur=coeur;
