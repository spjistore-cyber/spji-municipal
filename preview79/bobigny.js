// Source Est Ensemble, plan de collecte de Bobigny publié en mars 2026.
// Les secteurs sont estimés par calage sur le contour communal IGN.
const source='https://www.est-ensemble.fr/sites/default/files/est_ensemble_cartecollecte_a4_bobigny_bd.pdf';
const maps=require('./sectors.json');
function inside(x,y,ring){
 let hit=false;
 for(let i=0,j=ring.length-2;i<ring.length;j=i,i+=2){
  const u=ring[i],v=ring[i+1],w=ring[j],z=ring[j+1];
  if((v>y)!==(z>y)&&x<(w-u)*(y-v)/(z-v)+u)hit=!hit;
 }
 return hit;
}
function sectors(a){
 if(a?.code!=='93008'||!Array.isArray(a.coords)||a.coords.length!==2||!a.coords.every(Number.isFinite)||!a.number||!a.street)return null;
 const east=(a.coords[0]-2.41)*73300,north=(a.coords[1]-48.9)*111200;
 const x=10*(19.4797045+east*.132663212+north*.00115642318);
 const y=10*(498.672905+east*.0010230968-north*.13260358);
 if(!inside(x,y,maps[0][0][1]))return null;
 return maps.map(polys=>{
  const labels=new Set();
  for(const [dx,dy] of [[0,0],[16,0],[-16,0],[0,16],[0,-16],[11,11],[-11,11],[11,-11],[-11,-11]]){
   let code=0;
   for(const [id,ring] of polys)if(inside(x+dx,y+dy,ring))code=id;
   labels.add(code);
  }
  return [...labels];
 });
}
function bins(a){
 const sectorsAtHome=sectors(a);
 if(!sectorsAtHome)return [];
 const [om,bio,glass,green]=sectorsAtHome;
 const result=[];
 function add(kind,name,calendar){
  const dates=[];
  for(let n=0;n<365;n++){
   const d=new Date(Date.UTC(2026,0,n+1)),iso=d.toISOString().slice(0,10);
   const week=1+Math.floor((n+3)/7);
   if(iso<'2026-03-25'||!calendar(d.getUTCDay(),week,iso))continue;
   if(kind!=='glass'&&kind!=='green'&&['04-06','05-01','05-08','05-14','05-25','07-14','08-15','11-01','11-11','12-25'].includes(iso.slice(5)))continue;
   dates.push(iso);
  }
  if(dates.length)result.push({id:'auto:ee26:'+kind,name,source,color:'',automatic:true,estimated:true,dates,completeYears:['2026']});
 }
 add('bulky','Encombrants',day=>day===1);
 add('om','Ordures ménagères',day=>om.every(s=>[[],[4],[2,4,6],[3,6]][s].includes(day)));
 add('tri','Emballages et papiers',day=>om.every(s=>[[],[5],[5],[2,5]][s].includes(day)));
 add('food','Déchets alimentaires',day=>bio.every(s=>[null,4,5][s]===day));
 add('glass','Verre',(day,week)=>glass.every(s=>s===1?day===5&&week%2===1:s===2?day===5&&week%2===0:s===3&&day===3&&week%2===0));
 if(green.length===1&&green[0]===1)add('green','Déchets végétaux',(day,week,iso)=>day===3&&week%2===1&&iso>='2026-03-25');
 return result;
}
module.exports={bins,sectors,source};
