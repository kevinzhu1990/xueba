"""Version-specific content review. Run from the repository root."""
import argparse, datetime, hashlib, json, re, sys
from pathlib import Path
from collections import Counter
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
STORE=ROOT/'review'
OUT=ROOT/'output'
BASE_SHA='39be09c7b20ce9233d6dbafaef437ebd8d712d33b44cf232b424a95a893ef892'
def encode(obj):
    return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def digest(obj):
    return hashlib.sha256(encode(obj).encode()).hexdigest()
def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def extract():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome')
        p=browser.new_page()
        url='https://review.invalid/'
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        def serve(route):
            path=route.request.url.split('?')[0]
            if not path.startswith(url):return route.abort()
            file=(ROOT/(path[len(url):] or 'index.html')).resolve()
            if not file.is_relative_to(ROOT) or not file.is_file():return route.abort()
            route.fulfill(path=file)
        p.route('**/*',serve)
        p.goto(url,wait_until='domcontentloaded')
        data,field=p.evaluate('''()=>{
          if(!XUEBA_RUNTIME_STATUS.ready)throw Error(JSON.stringify(XUEBA_RUNTIME_STATUS.errors));
          return [DATA,fieldData];
        }''')
        anchor='const target=i=>course?yue(i):en(i);'
        html=(ROOT/'english/index.html').read_text()
        if html.count(anchor)!=1:raise ValueError('单词小岛提取入口变化')
        probe="""window.reviewIsland=()=>{
          const list=terms.map((row,i)=>{
            course=0;const meaning=cn(i);course=1;
            return [row,meaning,cn(i),yue(i),i<720?bank[Math.floor(i/20)][0]:'增补'];
          });
          course=0;
          const audio=terms.map((row,i)=>{
            const old=schoolIds[i];
            const pair=[0,1].map(lang=>old<48?[voices,yueVoices][lang][words[old][0]]:
                  (i<720?clips[720*lang+i]:extraAudio[lang*extra.length+i-720]));
            return [row[0],list[i][3],...pair,pictures[i]||'',photoIds.indexOf(i)];
          });
          return [list,words,cantonese,dialogues,studyBooks,audio,voices,yueVoices,yueLines,lessonVoices,dialogueClips];
        };"""
        p.route(url+'english/',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=html.replace(anchor,anchor+probe)))
        p.goto(url+'english/',wait_until='domcontentloaded')
        terms,words,yue,dialogs,books,audio,*clips=p.evaluate('window.reviewIsland()')
        browser.close()
        if errors:raise ValueError(errors[:3])
    rows={}
    def add(k,v):
        if k in rows:raise ValueError('重复编号 '+k)
        rows[k]=v
    for subject,d in data.items():
        for i,q in enumerate(d['questions']):
            add('Q/'+subject+'/'+q['id'],dict(q,position=i))
        for i,c in enumerate(d['cards']):
            if c.get('choices'):c['choices'].sort()
            key=c.get('sourceQ') or digest([c.get('front'),c.get('word'),c.get('say')])[:24]
            add('C/'+subject+'/'+key,c)
    for i,f in enumerate(field):add('F/自然观察/'+str(i),f)
    for name,seq in [('分级词汇',terms),('英语例句',words),('粤语例句',yue),('情景对话',dialogs),('教材分组',books)]:
        for i,row in enumerate(seq):add('I/'+name+'/'+str(i),row)
    add('I/音频/映射',clips)
    for i,pair in enumerate(audio):
        for file in pair[2:4]:
            if not file or not file.startswith('media/') or not (ROOT/'english'/file).is_file():
                raise ValueError('缺少录音 '+str(pair))
        add('A/词图与读音/'+str(i),pair)
    for folder in ['english/media','field']:
        for f in sorted((ROOT/folder).rglob('*')):
            if f.is_file() and f.suffix.lower() in {'.mp3','.webp','.png','.jpg'}:
                add('M/'+str(f.relative_to(ROOT)),hashlib.sha256(f.read_bytes()).hexdigest())
    return rows

def validate_record(r):
    if not isinstance(r,dict) or set(r)!=set('id version status reviewer date evidence note'.split()):
        raise ValueError('审核记录字段不完整')
    if not all(isinstance(v,str) and v.strip() for v in r.values()):raise ValueError('审核字段不能为空')
    if r['status'] not in ('approved','rejected') or not re.fullmatch('[0-9a-f]{64}',r['version']):
        raise ValueError('状态或内容版本错误')
    if len(r['evidence'].strip())<6 or len(r['note'].strip())<6:raise ValueError('请写明教材页码或证据，以及判断依据')
    if datetime.date.fromisoformat(r['date'])>datetime.date.today()+datetime.timedelta(days=1):raise ValueError('复核日期错误')

def assess(rows,base,records):
    history={}
    for r in records:
        validate_record(r)
        history[r['id'],r['version']]=r
    result=[]
    for key in sorted(rows.keys()|base.keys()|{k for k,v in history}):
        version=digest(rows[key]) if key in rows else digest({'removed':key})
        r=history.get((key,version))
        if key not in rows and key.startswith('Q/'):state='题号缺失'
        elif r:state='已复核' if r['status']=='approved' else '已驳回'
        elif key not in rows:state='删除待审'
        elif base.get(key)==version:state='存量待审'
        else:state='变更待审' if key in base else '新增待审'
        result.append(dict(id=key,version=version,state=state,content=rows.get(key),review=r))
    return result

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--import-file',type=Path)
    ap.add_argument('--strict',action='store_true',help='存量未复核也阻止发布')
    args=ap.parse_args()
    OUT.mkdir(exist_ok=True)
    base=read(STORE/'baseline.json')
    if digest(base)!=BASE_SHA:raise ValueError('存量基线变动，不能用新基线绕过复核')
    rows=extract()
    slots=read(STORE/'positions.json')
    if digest(slots)!='d2f593684aeb651059c47d2f70738e5b76010df42eb54969a435ee8d0d2865eb':raise ValueError('题号清单变动')
    for key,slot in slots.items():
        if key not in rows or rows[key]['position']!=slot:raise ValueError('旧题号或顺序发生变化 '+key)
    log=STORE/'decisions.json'
    records=read(log)
    if args.import_file:
        batch=read(args.import_file)
        current={x['id']:x['version'] for x in assess(rows,base,records)}
        if not isinstance(batch,list) or not batch:raise ValueError('空审核单')
        seen=set()
        for r in batch:
            validate_record(r)
            if current.get(r['id'])!=r['version'] or r['id'] in seen:raise ValueError('重复、未知或过期的审核单 '+r['id'])
            seen.add(r['id'])
            last=next((item for item in reversed(records) if item['id']==r['id'] and item['version']==r['version']),None)
            if r==last:continue
            if last and r['date']<last['date']:raise ValueError('审核日期早于现有记录 '+r['id'])
            records.append(r)
        tmp=log.with_suffix('.tmp')
        tmp.write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
        tmp.replace(log)
    result=assess(rows,base,records)
    counts=Counter(x['state'] for x in result)
    print('内容检查',dict(counts),dict(Counter(x['id'].split('/')[0] for x in result)))
    page=(STORE/'desk.html').read_text().replace('/*DATA*/[]',encode(result).replace('<','\\u003c'))
    (OUT/'审核工作台.html').write_text(page)
    failed=[r for r in result if r['state']!='已复核' and (args.strict or r['state']!='存量待审')]
    (OUT/'blocked.json').write_text(encode(failed))
    if failed:
        for row in failed[:12]:print(row['state'],row['id'])
        sys.exit('发布已拦截，请处理 output/审核工作台.html')
if __name__=='__main__':main()
