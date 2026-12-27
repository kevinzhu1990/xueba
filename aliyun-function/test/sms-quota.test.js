const test=require('node:test');
const assert=require('node:assert/strict');
const {smsQuota}=require('../src/sms-quota');
const {smsProvider}=require('../src/providers');
const start=Date.parse('2026-12-27T15:55:30Z');
function store(){
  const data=new Map();
  return {data,get:async k=>data.get(k),create:async(k,v)=>!data.has(k)&&!!data.set(k,v)};
}
test('同号码跨进程同时申请只放行一次，重启后仍执行五次限制和跨日冷却',async()=>{
  const db=store(),phone='13800000001',send=t=>smsQuota(db,'key')(phone,t);
  const results=await Promise.all(Array.from({length:12},()=>send(start)));
  assert.equal(results.filter(x=>x==='ok').length,1);
  for(let i=1;i<5;i++)assert.equal(await send(start+i*60000),'ok');
  assert.equal(await send(start+250000),'phone');
  assert.equal(await send(start+270000),'wait');
  assert.equal(await send(start+300000),'ok');
  assert.ok(!JSON.stringify([...db.data]).includes(phone));
});
test('跨实例并发不能超过全站上限，次日恢复',async()=>{
  const db=store();
  const send=(i,t)=>smsQuota(db,'key',10)(String(i),t);
  const results=await Promise.all(Array.from({length:30},(_,i)=>send(i,start)));
  assert.equal(results.filter(x=>x==='ok').length,10);
  assert.equal(await send(44,start+1000),'daily');
  assert.equal(await send(44,start+300000),'ok');
});
test('无法防覆盖、无共享存储或配置错误时不发送',async()=>{
  assert.equal(smsProvider({SMS_KEY_ID:'a',SMS_KEY_SECRET:'b',SMS_SIGN:'x',SMS_TEMPLATE:'t',SMS_SCHEME:'s'}),null);
  await assert.rejects(smsQuota({create:async()=>true},'key')('p',start));
  for(const limit of ['0','NaN','-1','1.2'])assert.equal(await smsQuota(store(),'key',limit)('p',start),'daily');
});
