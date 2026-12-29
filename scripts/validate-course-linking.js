#!/usr/bin/env node
// 第六批校验：课程节点挂题覆盖率与先修解析。
// 用与后端 runtime.test.js 相同的方式加载题库（不含 index.html 内主银行，
// 主银行在浏览器启动时由同一 linkQuestions 挂题，逻辑一致）。
const fs = require("fs"), vm = require("vm"), path = require("path");
const root = path.resolve(__dirname, "..");
const ctx = {window:{}, console};
vm.createContext(ctx);
const files = [
  "data/questions/question-bank-loader.js","data/questions/math-extra-v2.js",
  "data/questions/olympiad-extra-v2.js","data/questions/reading.js",
  "data/questions/english.js","data/questions/physics.js","data/questions/chemistry.js",
  "data/questions/biology.js","data/questions/comprehensive-extra-v2.js",
  "data/questions/history-extra-v2.js","data/questions/geography-extra-v2.js",
  "data/questions/idiom.js","data/cantonese.js",
  "data/curriculum/math-curriculum.js","data/curriculum/reading-curriculum.js",
  "data/curriculum/english-curriculum.js","data/curriculum/science-curriculum.js",
  "data/curriculum-enhancements.js"
];
for (const f of files) vm.runInContext(fs.readFileSync(path.join(root, f), "utf8"), ctx, {filename:f});
const subjects = ["math","olympiad","reading","english","cantonese","physics","chemistry","biology","comprehensive","history","geography","idiom"];
const data = Object.fromEntries(subjects.map(s => [s, {questions:[], cards:[]}]));
data.cantonese = ctx.window.XUEBA_CANTONESE.buildSubject();
ctx.window.applyCurriculumEnhancements(data);
ctx.window.XUEBA_QUESTION_BANK.append(data);
const link = ctx.window.XUEBA_COURSE_LINK;
const cov = link.linkQuestions(data);
console.log(`课程节点：共 ${cov.nodes}（手写 ${cov.handNodes} + 标签派生 ${cov.tagNodes}）`);
console.log(`挂题覆盖：${cov.linked}/${cov.total}（${cov.pct}%），手写节点 ${cov.hand}，标签节点 ${cov.tagged}，未分类 ${cov.unclassified}`);
for (const [s, st] of Object.entries(cov.bySubject)) {
  if (st.total) console.log(`  ${s}: ${st.hand + st.tagged}/${st.total} 已挂，未分类 ${st.unclassified}`);
}
const errors = [];
if (cov.handNodes !== 33) errors.push(`手写节点应为 33，实际 ${cov.handNodes}（占位节点未清理干净？）`);
if (cov.pct < 90) errors.push(`挂题覆盖率 ${cov.pct}% 低于 90%`);
if (cov.linked + cov.unclassified !== cov.total) errors.push("覆盖统计不闭合");
// 每道已挂题的 nodeId 必须能解析到真实节点
for (const s of subjects) for (const q of data[s].questions) {
  if (q.sameAs != null || q.retired) continue;
  const ref=link.lookup(q);
  if (ref.nodeId && !link.nodeById(ref.nodeId)) errors.push(`${s}: nodeId ${ref.nodeId} 解析不到节点`);
  if (!ref.nodeId && ref.nodeSource !== "unclassified") errors.push(`${s}: 未挂题但未标记未分类`);
}
// 先修解析：手写节点 prerequisiteIds 必须全部指向存在节点
for (const n of link.COURSE_MAP) for (const id of n.prerequisiteIds || []) {
  if (!link.nodeById(id)) errors.push(`节点 ${n.id} 先修 ${id} 不存在`);
}
// 重复调用幂等：节点数不增长
const again = link.linkQuestions(data);
if (again.nodes !== cov.nodes) errors.push(`linkQuestions 非幂等：${cov.nodes} -> ${again.nodes}`);
if (errors.length) { console.error("课程挂题校验失败："); errors.slice(0, 20).forEach(e => console.error("- " + e)); process.exit(1); }
console.log("课程挂题校验通过。");
