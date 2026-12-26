"""Run from the repo with python3 scripts/validate-runtime.py [published_url]."""
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from threading import Thread
import re,sys
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
ThreadingHTTPServer.request_queue_size=64
http=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
Thread(target=http.serve_forever,daemon=True).start()
url=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:%s/'%http.server_port
for path in ['index.html','adaptive-engine.js','english/index.html','english/whale.webp','responsive.css','data/curriculum/term-practice.js']:
    assert (root/path).read_bytes()==(root/'aliyun-function/public'/path).read_bytes(),path
for path in set(re.findall(r'media/[a-f0-9/]+\.(?:webp|mp3)',(root/'english/index.html').read_text())):
    assert (root/'english'/path).read_bytes()==(root/'aliyun-function/public/english'/path).read_bytes(),path
with sync_playwright() as pw:
    b=pw.chromium.launch(channel="chrome")
    t=b.new_page(viewport=dict(width=375,height=812))
    errors=[]
    t.on("pageerror",lambda e:errors.append(str(e)))
    t.goto(url,timeout=90000)
    t.click('.auth-card .sun')
    print(t.evaluate(r"""()=>{
      const must=(v,msg)=>{if(!v)throw Error(msg)};
      must(XUEBA_RUNTIME_STATUS.ready&&Object.keys(DATA).length===12,'bootstrap');
      must(termUnits.length===48,'term count');
      for(const unit of termUnits){
        must(unit.items.length===4&&unit.items.every(({i,q})=>q===DATA[unit.key].questions[i]&&q.gradeMin===unit.g&&q.semester===unit.h&&q.tag===unit.tag),'term mapping');
      }
      let all=0,active=0,oral=0,seen=new Set(),cards=0;
      for(const [k,d] of Object.entries(DATA)){
        const unique=new Set();
        for(const q of d.questions){
          all++;must(q.q&&q.id&&!seen.has(q.id)&&q.o.length===4&&q.o.every(x=>String(x).trim())&&new Set(q.o).size===4&&Number.isInteger(q.a)&&q.o[q.a],q.id);
          seen.add(q.id);
          const z=shuffleQuestionOptions(q);must(z.o[z.a]===q.o[q.a],q.id);
          if(q.id.startsWith("v2-math-average-")){
            const [a,b]=q.q.match(/得(\d+)分和(\d+)分/).slice(1).map(Number);
            must((a+b)/2===Number(q.o[q.a])&&q.explain.includes(a+'＋'+b+'＝'+(a+b))&&q.explain.includes((a+b)+'÷2＝'+(a+b)/2),q.id+' average');
          }
          if(q.retired==='口算专项')oral++;
          if(q.retired||q.sameAs!=null)continue;
          const key=JSON.stringify([tidy(q.text),tidy(q.q)]);
          must(!unique.has(key),q.id+' duplicate');unique.add(key);
          must(q.gradeMin>=0&&q.gradeMin<=7&&q.explain&&!/^正确答案是|^答案：|NaN|undefined/.test(q.explain),q.id+' reason');
          must(!/单词 .*的第一个字母是|亡命之徒/.test(q.q),q.id);
          if(q.gradeMin<=6)active++;
        }
        for(const c of d.cards){
          cards++;must((c.word&&c.mean||c.front&&c.back)&&!String(c.back).includes('前置知识：')&&(!c.choices||c.choices.includes(c.answer)),k+' card');
        }
      }
      must(all>=4414&&active>2000&&oral>400&&cards>1300,'missing bank');
      must(DATA.geography.questions.find(q=>q.id==="geography-119").o[DATA.geography.questions.find(q=>q.id==="geography-119").a]==='巴西高原','plateau');
      for(let grade=1;grade<=6;grade++){
        store.grade=grade;
        for(const h of [1,2]){
          chooseTerm(grade,h);
          const units=termUnits.filter(u=>u.g===grade&&u.h===h);
          must(units.length===(grade<5?3:6)&&new Set(units.map(u=>u.key)).size===3,'term subjects');
          for(const u of units){
            beginTerm(termUnits.indexOf(u),'all');
            must(testQueue.length===4&&testQueue.every(x=>u.items.includes(x)),'term selection');
          }
        }
        for(const [k,d] of Object.entries(DATA)){
          curSubject=k;const items=unmasteredItems(k,'all');
          must(items.every(x=>x.q.gradeMin<=grade&&!x.q.retired&&x.q.sameAs==null)&&visibleLearnCards(d.cards).every(c=>c.minSchool<=grade),k+grade);
        }
      }
      store.grade=1;curSubject='math';beginLearnSession(DATA.math.cards,'sample');
      for(let i=0;i<12;i++)document.getElementById('learnNext').click();
      must(recallRound.length===6&&learnDeck.every(x=>recallRound.includes(x)),'learning loop');
      topicPractice('口算专项');must(testQueue.length>0&&testQueue.every(x=>x.q.retired==='口算专项'&&x.q.gradeMin===1),'oral');
      document.querySelectorAll('#qOptions button').forEach(btn=>{if(!answered&&btn.textContent!==correctText(testQueue[0].i))btn.click()});
      must(answered&&!autoNextTimeout,'wrong timer');
      const record={},q={id:'practice',tag:'example',practiceType:'application',type:'single-choice'};
      let r;for(let n=0;n<6;n++)r=XUEBA_ADAPTIVE.updateMastery(record,'math',{...q,practiceType:n%2?'recall':'application'},true);
      must(r.masteryLevel===4,'mastery');
      return {all,active,oral,cards}
    }"""))
    t.wait_for_timeout(3250)
    assert t.evaluate("answered&&testIdx===0")
    assert not errors,errors
    t.reload(timeout=90000)
    t.wait_for_selector("#home.active")
    assert t.evaluate("dailyCount()") == 1
    # Missing source files must not shift progress onto another question.
    t.route("**/data/questions/reading.js*",lambda route:route.abort())
    t.reload(timeout=90000)
    assert t.get_by_role("button",name="重新加载").is_visible()
    t.unroute("**/data/questions/reading.js*")
    t.get_by_role("button",name="重新加载").click()
    t.wait_for_selector("#home.active")
    assert t.evaluate("dailyCount()") == 1
    b.close()
http.shutdown()
