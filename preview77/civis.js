const {norm}=require('./territories');
const root='https://calendrier.collecte.civis.re/';
const communes={'97401':'97425','97404':'97427','97405':'97429','97414':'97450','97416':'97410','97424':'97413'};
function select(rows,number){
 if(!Array.isArray(rows))return null;
 const matches=rows.filter(x=>norm(x.numero)===norm(number)&&norm(number));
 // The official selector auto-selects the sole street entry with number 0.
 const row=rows.length===1&&String(rows[0].numero)==='0'?rows[0]:matches.length===1?matches[0]:null;
 return /^[1-9]\d*$/.test(row?.id_abonne)?row.id_abonne:null;
}
async function resolve(a,fetcher){
 const cp=communes[a.code];
 if(!cp||!a.street||!a.number)return null;
 async function read(file,fields){
  const options=fields?{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:Object.entries(fields).map(([k,v])=>k+'='+encodeURIComponent(v)).join('&')}:{};
  const r=await fetcher(root+file,options);
  if(!r.ok)throw Error('CIVIS '+r.status);
  return r;
 }
 const [home,streets]=await Promise.all([read('').then(r=>r.text()),read('recherche_voie.php',{q:a.street,c:cp}).then(r=>r.json())]);
 const years=[...new Set(Array.from(home.matchAll(/calendriers(20\d\d)\//g),m=>m[1]))];
 if(years.length!==1||streets.incomplete_results||streets.total_count!==streets.items.length)return null;
 const exact=streets.items.filter(x=>norm(x.text)===norm(a.street)&&norm(x.id)===norm(a.street));
 if(exact.length!==1)return null;
 const numbers=await (await read('recherche_numero.php',{term:exact[0].id,code_postal:cp})).json();
 const id=select(numbers,a.number);
 if(!id)return null;
 const sector=(await (await read('recherche_calendrier.php',{id})).text()).trim();
 if(!/^[A-Z0-9_-]{1,24}$/.test(sector))return null;
 const url=root+'calendriers'+years[0]+'/'+sector+'.pdf';
 const pdf=await fetcher(url,{headers:{Range:'bytes=0-4'}});
 if(!pdf.ok||String.fromCharCode(...new Uint8Array(await pdf.arrayBuffer()).slice(0,5))!=='%PDF-')return null;
 return {title:'Ouvrir le calendrier CIVIS '+years[0]+' · secteur '+sector,url,civis:true};
}
function link(data){
 return data.datasets?.find(x=>x.civis&&/^https:\/\/calendrier\.collecte\.civis\.re\/calendriers20\d\d\/[A-Z0-9_-]{1,24}\.pdf$/.test(x.url));
}
module.exports={select,resolve,link};
