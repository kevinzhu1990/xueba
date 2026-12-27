# 小学霸教研审核

## 老师如何使用

1. 完整解压审核包，打开 output/审核工作台.html。所有资料均在本机。修改前先备份已导出的审核单，不要使用无痕模式保存草稿。
2. 优先选“待处理变更”。存量回查可按学科、起始年级和关键词分工。先看实验安全、科学事实、计算、题意不唯一、教材范围和粤语发音。停用题会注明。题目、卡片、媒体和词条录音对应关系各有独立编号。
3. 先自己作答，再看标答。逐个排除其他选项，核对解析、单位、年级、版本和题意。低年级优先使用能读懂的生活场景。审听时核对实际读音、语种和图文匹配。打不开音频或不能确定的条目不要通过。
4. 填审核人代号、依据和意见。依据可写出版社、年级册次、年份和页码，或权威资料链接、验算过程。不同教材或口音存在差异时写清适用范围。通过须逐项确认。驳回请写具体原因。使用教研代号，勿填写学生资料、个人联系方式、密钥或未授权教材原文。代码仓库公开，台账随仓库可读。
5. 每批点“导出审核单”，把 JSON 交给维护人。工作台记录是草稿，以维护人导入后仓库中的记录为准。重新导出可包含先前条目。不要改写文件里的版本号。两位老师意见冲突时由负责人复核后追加决定。

## 维护人

运行环境为 Python 3.10 以上、Chrome、Node.js 22。在仓库根目录执行以下命令。

```sh
python3 -m pip install playwright==1.58.0
python3 scripts/content-review.py
python3 scripts/content-review.py --import-file /实际路径/审核单.json
python3 scripts/test-review.py
node scripts/sync-deploy-mirror.js --check
python3 scripts/validate-runtime.py
python3 scripts/check-math-answers.py
python3 scripts/check-island-listening.py
```

首次运行即生成 output/审核工作台.html 和 output/blocked.json。发现待处理变更时命令以非零状态退出，工作台仍然可用。分发工作台要同时保留同级目录结构中的 english/media 和 field。导入前通过独立渠道核实审核人、依据和意见，核对 git diff。审核单是记录，不含审核人身份认证。脚本不会替老师签字或改正题目。

只在开发分支改题，保持旧题号和位置不动。修改题库后用 node scripts/sync-deploy-mirror.js 更新镜像。要下架错题，标记停用并复核相关卡片。先修复再重新生成工作台，旧版本审核单无法批准新版。已上线题发现重大问题时立即回退到最近安全且检查通过的版本，或紧急停用并让复核人确认这一版。驳回会阻止后续发布，不会主动替换之前的在线页面。

## 发布规则

* baseline.json 记录 19dd328 的内容版本，positions.json 记录旧题顺序。禁止用重新生成基线的方式解决校验失败。只追加 decisions.json。部署时原题号缺失或换位直接失败。新增、修改、删除、驳回都要处理。选项随机顺序已对学习卡归一化。
* 不变的存量可继续使用，状态为存量待审。所有项目需要人工复核时运行 python3 scripts/content-review.py --strict。GitHub 仓库变量 XUEBA_STRICT_REVIEW 设为 enabled 后，存量未审也会阻止发布。此严格模式适合正式商用验收。未完成复核时，不能把普通 CI 通过表述为全部人工审核通过。
* main 发布通过 .github/workflows/review.yml 执行。检查失败请看 Actions 日志与 pending-review 附件。只发布前台白名单文件。不在 Pages 发布脚本和台账。XUEBA_PUBLISH 关闭时只做检查。审核机制覆盖本仓库生成的内容和 Pages，不会管控绕过流程手动上传的阿里云函数包。打包前必须在同一提交完成相同检查。
* 更改审核程序、基线、发布配置或权限需单独复查。仓库管理员仍能改写规则。发布操作使用不同于出题人的复核人，避免自审。不要在公开仓库提交真实姓名或敏感材料。
