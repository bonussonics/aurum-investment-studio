export default {async fetch(req,env){
 const url=new URL(req.url),p=url.pathname;
 if(p==='/api/history'){
  const tick={gold:'GC=F',sp:'^GSPC',nas:'^NDX'}[url.searchParams.get('asset')];
  if(!tick)return new Response('Invalid asset',{status:400});
  try{const res=await fetch('https://query1.finance.yahoo.com/v8/finance/chart/'+encodeURIComponent(tick)+'?interval=1d&range=1y',{cf:{cacheTtl:60}});const j=(await res.json()).chart.result[0],c=j.indicators.quote[0].close;
  const data=j.timestamp.map((t,i)=>[t,c[i]]).filter(v=>v[1]>0);if(data.length<70)throw Error();return Response.json({data,asof:j.meta.regularMarketTime,price:j.meta.regularMarketPrice,source:'Yahoo Finance · '+tick})}catch{return Response.json({error:'Market feed unavailable'},{status:503})}
 }
 if(p==='/api/coach'){
  const account=url.searchParams.get('account')||'purich.forexmonday';
  if(!/^[a-z0-9.]{1,80}$/.test(account))return Response.json({error:'Invalid account'},{status:400});
  const page=account==='purich.forexmonday' && env.META_PAGE_ID ? env.META_PAGE_ID : account;
  if(!env.META_ACCESS_TOKEN)return Response.json({connected:false});
  try{const r=await fetch('https://graph.facebook.com/v27.0/'+encodeURIComponent(page)+'/posts?fields=message,created_time,permalink_url&limit=8',{headers:{Authorization:'Bearer '+env.META_ACCESS_TOKEN}});if(!r.ok)throw Error();return Response.json({connected:true,posts:(await r.json()).data})}catch{return Response.json({connected:false,error:true})}
 }
 if(p==='/yggdrasil.webp'){
  const [type,data]=files[p];
  return new Response(Uint8Array.from(atob(data),c=>c.charCodeAt(0)),{headers:{'Content-Type':type}});
 }
 const file=files[p];return file?new Response(file[1],{headers:{'Content-Type':file[0]+'; charset=utf-8'}}):new Response('Not found',{status:404})
}};
