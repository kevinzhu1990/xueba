# 小学霸家长账号部署

## 上线顺序

先保留当前函数版本和环境配置，确认 OSS_BUCKET、OSS_PREFIX、TOKEN_SECRET 与旧环境一致。不要重置密钥，不要在生产使用临时目录。部署包含 node_modules 的函数包，保留现有入口，使用 Node.js 20 或 22。先在测试环境核验，再切流。未启用新服务时只开放邮箱注册和密码登录。回滚前停用新注册，保留数据并将函数流量切回原版本。

## 配置

在函数计算的环境变量或密钥服务配置以下参数，不要发到聊天、提交仓库或放入网页。

* 短信需要 SMS_KEY_ID、SMS_KEY_SECRET、SMS_SCHEME、SMS_SIGN、SMS_TEMPLATE。使用独立的阿里云号码认证服务方案和只允许发送、核验验证码的服务凭据，模板参数为 code 和 min，纯数字 6 位、有效期 5 分钟。设置服务端限额和费用告警，进程内的限流无法覆盖多个函数实例。只支持中国大陆 +86。注册需要短信，登录用密码。
* 微信需要 WX_WEB_APP_ID、WX_WEB_SECRET、WX_WEB_REDIRECT。使用微信开放平台已通过审核的网站应用，授权回调域匹配实际站点。回调 URL 必须是登录页的完整 HTTPS 地址，包含正确的路径和末尾斜杠，不带查询串。例如 https://kevinzhu1990.github.io/xueba/ 仅在该域获批时适用。仅该地址显示扫码入口。不是公众号内授权。
* GET /api/auth/options 仅反映环境变量是否齐备，不能证明凭据、额度和回调可用。上线前使用自有测试账号完成真实短信收发与微信扫码，检查重复绑定和跨账号隔离。微信绑定需先登录，进入选择孩子档案页扫码，回到原浏览器输入家长密码确认。首次微信登录不会自动创建账号。当前不支持自助解绑，变更微信绑定需管理员核验后处理。
* 邮箱仍采用原来的账号密码方案，未验证邮箱所有权。手机号与邮箱独立注册，不能按昵称合并。密码找回沿用管理员核验后发放的一次性重置码。未配置邮件服务前不要向未验证邮箱发送恢复链接。

## 本地验证

在仓库根目录执行以下命令。手机和微信后端测试使用模拟服务，浏览器回归需要 Chrome。

```sh
(cd aliyun-function && npm ci --ignore-scripts && npm test)
node scripts/sync-deploy-mirror.js --check
python3 -m pip install playwright
python3 scripts/validate-runtime.py
```
