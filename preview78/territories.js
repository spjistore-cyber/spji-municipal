/* Opendatasoft adapters shared by Android and the live acceptance test. */
const territory = (()=>{
 const norm=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim()
 function sectors(rows,a){
  if(!/^\d+$/.test(a.number))return []
  const n=Number(a.number),list=[]
  for(const kind of ['OM','TRI']){
   const found=rows.filter(r=>r.codinsee===a.code&&norm(r.typvoie+' '+r.libvoie)===norm(a.street)&&r.cat_secteur===kind&&
     [n%2?'I':'P','B'].includes(r.icote)&&/^\d+$/.test(r.num_debut)&&/^\d+$/.test(r.num_fin)&&+r.num_debut<=n&&+r.num_fin>=n)
   if(found.length===1&&!found[0].observation&&/^\d+$/.test(found[0].id_secteur))list.push(found[0])
  }
  return list
 }
 function calendar(rows,r){
  const valid=rows.filter(x=>x.id_secteur===r.id_secteur&&/^20\d\d-\d\d-\d\d$/.test(x.date_collecte)&&Number.isFinite(Date.parse(x.date_collecte))&&new Date(x.date_collecte).toISOString().slice(0,10)===x.date_collecte)
  if(!valid.length||valid.length!==rows.length)return null
  return {index:r.cat_secteur==='OM'?0:1,sector:r.id_secteur,description:r.libsecteur,
   dates:[...new Set(valid.map(x=>x.date_collecte))].sort(),exceptions:valid.filter(x=>x.exception==='O').map(x=>x.date_collecte)}
 }
 function distance(line,[x,y]){
  let min=Infinity
  const factor=111320*Math.cos(y*Math.PI/180)
  for(let i=1;i<line.length;i++){
   const a=(line[i-1][0]-x)*factor,b=(line[i-1][1]-y)*111320,u=(line[i][0]-x)*factor-a,v=(line[i][1]-y)*111320-b
   const t=Math.max(0,Math.min(1,-(a*u+b*v)/(u*u+v*v||1)))
   min=Math.min(min,Math.hypot(a+u*t,b+v*t))
  }
  return min
 }
 function segment(rows,a){
  const match=rows.filter(r=>norm(r.libelle_voie)===norm(a.street)&&r.geo_shape&&r.geo_shape.geometry&&r.geo_shape.geometry.type==='MultiLineString'&&r.geo_shape.geometry.coordinates.some(line=>distance(line,a.xy)<35))
  const days=[...new Set(match.map(r=>r.infobulle_pdi))]
  return days.length===1&&days[0]?days[0]:null
 }
 return {norm,sectors,calendar,segment,distance}
})()
if(typeof module!=='undefined')module.exports=territory
