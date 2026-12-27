'use strict';
const {createHmac}=require('node:crypto');
const DAY=86400000;
const dateKey=ms=>new Date(ms+8*3600000).toISOString().slice(0,10);

// Slots are immutable. Only a successful conditional create grants a send.
function smsQuota(storage,secret,limit=160) {
  if(!/^\d+$/.test(String(limit)) || !Number.isSafeInteger(Number(limit)) || Number(limit)>100000) limit=0;
  limit=Number(limit);
  let checkedDay='';
  async function available(prefix,cap) {
    let low=1,high=cap+1;
    while(low<high) {
      const mid=Math.floor((low+high)/2);
      if(await storage.get(prefix+mid+'.json'))low=mid+1;
      else high=mid;
    }
    return low;
  }
  return async function reserve(phone,now=Date.now()) {
    if(!limit)return 'daily';
    const day=dateKey(now),base='sms-quota/'+day+'/';
    if(checkedDay!==day){
      // Detect buckets where the forbid-overwrite header is ignored.
      const probe=base+'probe.json';
      await storage.create(probe,{probe:true});
      if(await storage.create(probe,{probe:true}))throw Error('Conditional writes unavailable');
      checkedDay=day;
    }
    const global=base+'total-';
    if(await storage.get(global+limit+'.json'))return 'daily';
    const id=createHmac('sha256',secret).update('sms-quota:'+phone).digest('hex');
    const prefix=base+id+'-';
    const n=await available(prefix,5);
    if(n>5)return 'phone';
    let last;
    if(n>1)last=await storage.get(prefix+(n-1)+'.json');
    else if(dateKey(now-60000)!==day) {
      const prev='sms-quota/'+dateKey(now-DAY)+'/'+id+'-';
      const count=await available(prev,5)-1;
      if(count)last=await storage.get(prev+count+'.json');
    }
    if(last && now-last.at<60000)return 'wait';
    if(!await storage.create(prefix+n+'.json',{at:now}))return 'wait';
    for(let i=await available(global,limit);i<=limit;i++) {
      if(await storage.create(global+i+'.json',{at:now})) {
        if(i===Math.ceil(limit*0.8)||i===limit)console.warn('SMS_QUOTA',{day,used:i,limit});
        return 'ok';
      }
    }
    return 'daily';
  };
}
module.exports={smsQuota};
