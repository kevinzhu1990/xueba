'use strict';

function smsProvider(env = process.env) {
  const {SMS_KEY_ID:accessKeyId, SMS_KEY_SECRET:accessKeySecret, SMS_SIGN:signName,
    SMS_TEMPLATE:templateCode, SMS_SCHEME:schemeName} = env;
  if (!(env.OSS_BUCKET || env.OSS_BUCKET_NAME)) return null;
  if (![accessKeyId,accessKeySecret,signName,templateCode,schemeName].every(Boolean)) return null;
  const sdk = require('@alicloud/dypnsapi20170525');
  const { $OpenApiUtil } = require('@alicloud/openapi-core');
  const client = new sdk.default(new $OpenApiUtil.Config({
    accessKeyId,accessKeySecret,endpoint:'dypnsapi.aliyuncs.com',regionId:'cn-hangzhou',
    connectTimeout:4000,readTimeout:8000
  }));
  return {
    async send(phoneNumber) {
      const {body} = await client.sendSmsVerifyCode(new sdk.SendSmsVerifyCodeRequest({
        phoneNumber,schemeName,signName,templateCode,countryCode:'86',
        templateParam:JSON.stringify({code:'##code##',min:'5'}),
        validTime:300,interval:60,codeLength:6,codeType:1,duplicatePolicy:1,returnVerifyCode:false
      }));
      return body.code==='OK' && body.success===true;
    },
    async verify(phoneNumber,verifyCode) {
      const {body} = await client.checkSmsVerifyCode(new sdk.CheckSmsVerifyCodeRequest({
        phoneNumber,verifyCode,schemeName,countryCode:'86'
      }));
      return body.code==='OK' && body.success===true && body.model?.verifyResult==='PASS';
    }
  };
}

function wechatProvider(env = process.env) {
  const {WX_WEB_APP_ID:appid,WX_WEB_SECRET:secret,WX_WEB_REDIRECT:redirect} = env;
  if (!appid || !secret || !/^https:\/\/[^?#]+$/.test(redirect||'')) return null;
  return {
    appid,redirect,
    async exchange(code) {
      const query = new URLSearchParams({appid,secret,code,grant_type:'authorization_code'});
      const res = await fetch('https://api.weixin.qq.com/sns/oauth2/access_token?'+query,
        {redirect:'error',signal:AbortSignal.timeout(8000)});
      const data = await res.json();
      if (!res.ok || data.errcode || !data.access_token || !data.openid) return null;
      return data.openid;
    }
  };
}
module.exports = {smsProvider,wechatProvider};
