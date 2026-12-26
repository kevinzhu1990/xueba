#!/usr/bin/env node
// 把根目录（唯一源码）同步到阿里云函数部署镜像 aliyun-function/public/。
// 用法：node scripts/sync-deploy-mirror.js [--check]
// --check 只比对不写入，不一致时退出码为 1，可用于 CI / 发布前检查。
const fs = require('node:fs');
const path = require('node:path');

const root = path.resolve(__dirname, '..');
const mirror = path.join(root, 'aliyun-function', 'public');
const checkOnly = process.argv.includes('--check');

// 根目录中需要进入部署镜像的静态文件/目录
const ENTRIES = [
  'index.html',
  'admin.html',
  'adaptive-engine.js',
  'manifest.json',
  'responsive.css',
  'data',
  'english',
  'field',
];

function listFiles(base, rel = '') {
  const abs = path.join(base, rel);
  if (!fs.existsSync(abs)) throw new Error('缺少源文件或目录 '+rel);
  if (fs.lstatSync(abs).isSymbolicLink()) throw new Error('跳过符号链接 '+rel);
  if (fs.statSync(abs).isFile()) return [rel];
  return fs.readdirSync(abs).filter(name => !name.startsWith(".")).flatMap(name => listFiles(base, path.join(rel, name)));
}

let drift = 0;
const stale = ENTRIES.flatMap(entry => fs.existsSync(path.join(mirror, entry)) ? listFiles(mirror, entry) : [])
  .filter(rel => !fs.existsSync(path.join(root, rel)));
if (stale.length) {
  console.error('镜像多出文件，请手动核对', stale);
  process.exitCode = 1;
}
for (const entry of ENTRIES) {
  for (const rel of listFiles(root, entry)) {
    const src = path.join(root, rel);
    const dst = path.join(mirror, rel);
    const same = fs.existsSync(dst) && fs.readFileSync(src).equals(fs.readFileSync(dst));
    if (same) continue;
    drift += 1;
    if (checkOnly) {
      console.log(`不一致: ${rel}`);
    } else {
      fs.mkdirSync(path.dirname(dst), {recursive: true});
      fs.copyFileSync(src, dst);
      console.log(`已同步: ${rel}`);
    }
  }
}

if (drift === 0 && stale.length) process.exit(1);
if (drift === 0) {
  console.log('部署镜像与根目录一致。');
} else if (checkOnly) {
  console.error(`部署镜像有 ${drift} 个文件与根目录不一致，运行 node scripts/sync-deploy-mirror.js 同步。`);
  process.exit(1);
} else {
  console.log(`同步完成，共更新 ${drift} 个文件。`);
}
