const test=require('node:test');
const assert=require('node:assert/strict');
const {createApp}=require('../src/app');
const password='Strong-test-123';
function fixture(enabled=true){
  const db=new Map();
  const storage={
    get:async key=>structuredClone(db.get(key)),
    put:async (key,value)=>db.set(key,structuredClone(value)),
    create:async (key,value)=>{
      if(db.has(key))return false;
      db.set(key,structuredClone(value));return true;
    }
  };
  const sms=enabled?{send:async ()=>true,verify:async (phone,code)=>phone==='13800000001'&&code==='123456'}:null;
  const wechat=enabled?{appid:'test',redirect:'https://example.org/',exchange:async code=>code==='invalid'?null:'mock-user'}:null;
  const app=createApp({storage,sms,wechat,tokenSecret:'local-test'});
  return async (path,body,token,status=200,method='POST')=>{
    const res=await app.handle({method,path:'/api/'+path,headers:token?{authorization:'Bearer '+token}:{},body:JSON.stringify(body)});
    assert.equal(res.statusCode,status,path+' '+res.statusCode);
    return JSON.parse(res.body);
  };
}
test('未开通服务时不允许绕过短信验证，保留邮箱登录',async()=>{
  const call=fixture(false);
  assert.deepEqual(await call('auth/options',{},null,200,'GET'),{sms:false,wechat:null});
  await call('register',{username:'13900000002',password,smsCode:'123456'},null,503);
  await call('auth/wechat/login',{code:'valid'},null,503);
  await call('register',{username:'A_B@example.org',password});
  await call('login',{username:'a/b@example.org',password},null,401);
  assert.ok((await call('login',{username:'a_b@example.org',password})).token);
});
test('中国大陆手机号规范化、发送限流、错误验证码和重复账号',async()=>{
  const call=fixture(),username='+86 138-0000-0001';
  await call('auth/sms',{username:'123'},null,400);
  await call('auth/sms',{username});
  await call('auth/sms',{username:'13800000001'},null,429);
  await call('register',{username,password},null,403);
  await call('register',{username,password,smsCode:'654321'},null,403);
  await call('register',{username,password,smsCode:'123456'});
  await call('register',{username,password,smsCode:'123456'},null,409);
  assert.equal((await call('login',{username:'13800000001',password})).username,'13800000001');
  await call('login',{username,password:'incorrect'},null,401);
});
test('微信不能自动建号、冒绑或跨家庭读取孩子',async()=>{
  const call=fixture(),code='valid';
  const a=await call('register',{username:'first@example.org',password});
  const b=await call('register',{username:'second@example.org',password});
  await call('children',{children:[{id:'a1',name:'小星'}]},a.token,200,'PUT');
  await call('auth/wechat/login',{code},null,404);
  await call('auth/wechat/bind',{code,password},null,401);
  await call('auth/wechat/bind',{code,password:'wrong'},a.token,403);
  await call('auth/wechat/bind',{code,password},a.token);
  await call('auth/wechat/bind',{code,password},b.token,409);
  await call('auth/wechat/login',{code:'invalid'},null,401);
  const wx=await call('auth/wechat/login',{code});
  assert.equal(wx.username,'first@example.org');
  assert.equal((await call('children',{},wx.token,200,'GET')).children[0].id,'a1');
  assert.deepEqual((await call('children',{},b.token,200,'GET')).children,[]);
});
