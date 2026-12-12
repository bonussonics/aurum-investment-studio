export function positions(rows,marks){
 const p={};
 for(const r of [...rows].sort((a,b)=>a.date.localeCompare(b.date))){
  const id=r.symbol;
  const x=p[id]??={symbol:id,type:r.type,currency:r.currency,units:0,cost:0,realized:0};
  if(x.currency!==r.currency||x.type!==r.type)throw Error('ประเภทหรือสกุลเงินของสินทรัพย์เดิมไม่ตรงกัน');
  const total=r.qty*r.price*r.fx;
  if(r.side==='buy'){x.units+=r.qty;x.cost+=total+r.fee}
  else{if(r.qty>x.units+1e-9)throw Error('จำนวนขายเกินจำนวนที่ถือในวันนั้น');const sold=x.cost*r.qty/x.units;x.cost-=sold;x.units-=r.qty;x.realized+=total-r.fee-sold}
  x.last=r;
 }
 return Object.values(p).map(x=>{const m=marks[x.symbol]||x.last;const value=x.units*m.price*m.fx;return {...x,value,unrealized:value-x.cost,mark:m}});
}
// Ridge regression fitted only to earlier daily log returns.
export function project(prices,h){
 const returns=prices.slice(1).map((v,i)=>Math.log(v/prices[i]));
 function predict(rs,start){
  let xx=.001,xy=0;const sample=rs.slice(-60);const avg=sample.reduce((a,b)=>a+b,0)/sample.length;
  for(let i=1;i<sample.length;i++){xx+=(sample[i-1]-avg)**2;xy+=(sample[i-1]-avg)*(sample[i]-avg)}
  let r=sample.at(-1),p=start;return Array.from({length:h},()=>{r=avg+(xy/xx)*(r-avg);p*=Math.exp(r);return p});
 }
 const path=predict(returns,prices.at(-1));let model=0,base=0,n=0;
 for(let i=Math.max(30,prices.length-65);i<prices.length-h;i++){const y=prices[i+h];model+=Math.abs(predict(returns.slice(0,i),prices[i]).at(-1)-y);base+=Math.abs(prices[i]-y);n++}
 return {path,mae:model/n,baseline:base/n,n};
}
