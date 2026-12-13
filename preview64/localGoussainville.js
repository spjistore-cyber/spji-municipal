// Goussainville adapter for a private Expo workspace. Only the municipal code goes to the calendar server.
const base=require('./city95280.json')
let data=base
const {addressNumber} = require('./addressNumber')
const {kind} = require('./fallback')
const normalize = text => String(text || '').toLowerCase().normalize('NFD')
  .replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9]+/g,' ')
  .replace(/\bbd\b/g,'boulevard').replace(/\bav\b/g,'avenue').replace(/\br\b/g,'rue')
  .replace(/(\d)(bis|ter)\b/g,'$1 $2').trim()
const exact = new Map()
let list
function install(next){
 data=next;exact.clear()
 list = data.addresses.map(row=>{
  const key=normalize(row[0])
  exact.set(key, exact.has(key)?null:row)
  return [key.split(' '),row]
})
}
install(base)
function accept(d){
  if(d?.schema!==2||d.code!==base.code||!(Date.parse(d.generated)>Date.parse(data.generated))||Date.parse(d.generated)>Date.now()+300000)return false
  if(!/^20[0-9]{2}-12-31$/.test(d.validUntil)||d.validUntil<data.validUntil||+d.validUntil.slice(0,4)>new Date().getFullYear()+1)return false
  if(!Array.isArray(d.addresses)||d.addresses.length<6000||d.addresses.length>15000||!d.addresses.every(r=>r.length===6&&typeof r[0]==='string'&&r.slice(1,4).every((v,i)=>Number.isInteger(v)&&v>=-1&&(i===0?v<=5:i===1?[-1,0,1,6].includes(v):v<3))&&r[4]>2.38&&r[4]<2.56&&r[5]>48.95&&r[5]<49.11))return false
  if(!base.sources.every((v,i)=>d.sources[i]===v)||!d.sources.slice(2).every(s=>/^https:\/\/www\.calameo\.com\/read\/005578286[a-f0-9]{12}$/.test(s)))return false
  if(d.weekly.length!==7||JSON.stringify(base.bulky)!==JSON.stringify(d.bulky))return false
  if(![d.green,...d.weekly].every((days,i)=>Array.isArray(days)&&JSON.stringify(days.filter(v=>v<=base.validUntil))===JSON.stringify(i?base.weekly[i-1]:base.green)&&days.every((v,j)=>/^20[0-9]{2}-[0-9]{2}-[0-9]{2}$/.test(v)&&v<=d.validUntil&&(!j||v>days[j-1])&&new Date(v).toISOString().slice(0,10)===v&&(i||new Date(v).getUTCDay()===4))))return false
  install(d);return true
}
async function refreshLocal(address,fetcher,storage){
  if(address?.code!==base.code)return
  try{const saved=await storage.getItem('spji-95280');if(saved)accept(JSON.parse(saved))}catch{}
  const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),12000)
  try{
    const response=await fetcher('https://spjistore-cyber.github.io/spji-municipal/95280.json',{signal:controller.signal,redirect:'error'})
    if(!response.ok)return
    const raw=await response.text()
    if(raw.length<1600000&&accept(JSON.parse(raw)))await storage.setItem('spji-95280',raw)
  }catch{}finally{clearTimeout(timer)}
}
function searchLocal(query){
  const words=normalize(query).split(' ').filter(w=>w&&!['95190','95280','goussainville'].includes(w))
  const results=[]
  if(!words.length)return results
  for(const [tokens,row] of list){
    if(!words.every(w=>tokens.some(t=>/^\d+$/.test(w)?t===w:t.startsWith(w))))continue
    const parts=/^(\d+(?:\s+(?:bis|ter|quater|quinquies|[a-z]))?)\s+(.+)$/i.exec(row[0])
    if(!parts)continue
    results.push({type:'Feature',geometry:{type:'Point',coordinates:row.slice(4)},properties:{
      label:row[0]+' 95190 Goussainville',citycode:data.code,postcode:'95190',city:'Goussainville',
      housenumber:parts[1],street:parts[2],type:'housenumber'
    }})
    if(results.length>=8)break
  }
  return results
}

function localBins(address){
  if(String(address?.code)!==data.code)return []
  const number=addressNumber(address.number)
  const row=number&&address.street?exact.get(normalize(number+' '+address.street)):null
  const bins=[]
  function add(id,name,lidColor,dates,instruction,estimated){
    if(!dates?.length)return
    bins.push({id:'local:goussainville:'+id,name:name+(estimated?' · estimation':''),lidColor,
      dates:[...dates],source:data.sources[0],sources:data.sources,estimated,
      automatic:true,localFallback:true,instruction,singleReminder:true})
  }
  add('garden','Déchets végétaux','bleu',data.green,'La veille au soir',false)
  if(row){
    add('household','Ordures ménagères','gris',data.weekly[row[1]],row[1]>=4?'Avant 9 h':'Avant 12 h',true)
    add('recycling','Emballages et papiers','jaune',data.weekly[row[2]],'La veille au soir',true)
    add('bulky','Encombrants','',data.bulky[row[3]],'Dates 2026 uniquement',true)
  }
  return bins
}
function applyLocal(address,bins=[]){
  const other=bins.filter(b=>!b.localFallback)
  const local=localBins(address).map(b=>({...b,dates:b.dates.filter(d=>!other.some(x=>
    x.automatic&&kind(x.name)===kind(b.name)&&x.dates?.some(v=>v.slice(0,4)===d.slice(0,4))))}))
  return other.concat(local.filter(b=>b.dates.length))
}
function overrides(bins,values={}){
  return bins.map(b=>{
    const copy={...b}
    for(const key of ['color','bodyColor','lidColor']){
      const value=values[b.id]?.[key]
      if(typeof value==='string'&&value.length<=24)copy[key]=value
    }
    return copy
  })
}
module.exports={refreshLocal,searchLocal,localBins,applyLocal,overrides}
