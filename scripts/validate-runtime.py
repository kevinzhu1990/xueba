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
    t.on("pageerror",lambda e:errors.append(e.stack))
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
          if(c.sourceQ){
            const q=d.questions.find(q=>q.id===c.sourceQ);
            must(q&&!q.retired&&q.sameAs==null&&q.o[q.a]===c.answer&&q.gradeMin<=c.minSchool,c.sourceQ+' card mismatch');
          }
          must(!/可以尝味道|轻轻扇一点气味|左手\(左右相反\)|也不会迷路/.test(c.back+' '+c.front),k+' stale card');
          cards++;must((c.word&&c.mean||c.front&&c.back)&&!String(c.back).includes('前置知识：')&&(!c.choices||c.choices.includes(c.answer)),k+' card');
        }
      }
      const activeQuestions=Object.values(DATA).flatMap(d=>d.questions).filter(q=>!q.retired&&q.sameAs==null);
      for(const q of activeQuestions){
        must(!/中国的中国|它只存在于月球|它与地理无关|它是一条铁路|也不会迷路|左手\(左右相反\)/.test([q.q,q.text,...q.o,q.explain].join(' ')),q.id+' stale question');
        if(q.id==='geography-75'||q.id==='geography-83')must(q.q.includes('首都'),q.id);
        if(q.id.startsWith('v2-english-fill-'))must(/[一-龥]/.test(q.q)&&q.explain.includes(q.o[q.a]),q.id);
      }
      must(activeQuestions.filter(q=>q.id.startsWith('cantonese-')&&q.id.endsWith('-scene')).length===40,'missing Cantonese scenes');
      const pairs=activeQuestions.filter(q=>q.subject==='geography'&&q.q.includes('省会')).map(q=>q.focus);
      must(pairs.every(Boolean)&&new Set(pairs).size===pairs.length,'province duplicates');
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
          must(d.questions.filter(inScope).length>=6&&visibleLearnCards(d.cards).length>=6,k+grade+' insufficient practice');
          curSubject=k;const items=unmasteredItems(k,'all');
          must(items.every(x=>x.q.gradeMin<=grade&&!x.q.retired&&x.q.sameAs==null)&&visibleLearnCards(d.cards).every(c=>c.minSchool<=grade),k+grade);
        }
      }
      store.grade=1;curSubject='math';beginLearnSession(DATA.math.cards,'sample');
      for(let i=0;i<12;i++)document.getElementById('learnNext').click();
      must(recallRound.length===6&&learnDeck.every(x=>recallRound.includes(x)),'learning loop');
      topicPractice('口算专项');must(testQueue.length>0&&testQueue.every(x=>x.q.retired==='口算专项'&&x.q.gradeMin===1),'oral');
      questionClock.elapsed=2200;
      document.querySelectorAll('#qOptions button').forEach(btn=>{if(!answered&&btn.textContent!==correctText(testQueue[0].i))btn.click()});
      must(answered&&!autoNextTimeout,'wrong timer');
      must(store.answerRecords.at(-1).usedSeconds>=2.2&&store.dailyStats[todayKey()].studySeconds>=2.2,'answer duration');
      const old=DATA.geography.questions.findIndex(q=>q.id==='geography-121');
      store.qstats.geography={[old]:{wrongs:2}};store.wrong.geography=[old];
      must(!getWrongQuestions().some(x=>x.subject==='geography'&&x.i===old)&&!getParentReport().recentWrong.some(x=>x.q===DATA.geography.questions[old].q),'retired in report');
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
    p=b.new_page(viewport=dict(width=360,height=800))
    p.on("pageerror",lambda e:errors.append(e.stack))
    p.goto(url,timeout=90000)
    p.click('.auth-card .sun')
    print(p.evaluate("""()=>{
      window.checkTrail=(ok,msg)=>{if(!ok) throw Error(msg)};
      const grade=store.grade;
      switchAtlas(1);switchAtlas(0);
      checkTrail(new Set(atlasKeys).size===12,'atlas');
      for(let g=1;g<=6;g++){
        store.grade=g;
        for(const k of atlasKeys){
          const bank=DATA[k].questions, rows=makeStages(k).flat();
          checkTrail(rows.length===bank.filter(inScope).length&&new Set(rows.map(x=>x.i)).size===rows.length&&
            rows.every(x=>x.q===bank[x.i]&&inScope(x.q)&&x.q.gradeMin<=g),'scope '+k+g);
        }
      }
      store.grade=grade;
      openSubject('math');renderTrail(1);beginTrail(true);
      const deck=trailGroup.slice();
      for(let i=0;i<deck.length*2;i++)document.getElementById('learnNext').click();
      checkTrail(testMode==='isle'&&testQueue.length===deck.length&&testQueue.every(x=>deck.includes(x)),'deck');
      window.answerTrail=hit=>{
        const correct=correctText(testQueue[testIdx].i);
        [...document.querySelectorAll('#qOptions button')].find(x=>(x.textContent===correct)===hit).click();
        clearAutoNextTimers();nextQuestion();
      };
      const missed=testQueue[0].i;
      deck.forEach((_,i)=>answerTrail(i>0));
      document.getElementById('nextIsle').click();
      checkTrail(testQueue.length===1&&testQueue[0].i===missed,'retry');
      answerTrail(true);
      checkTrail(stageDone(deck)&&supplyBook().count===deck.length,'pass');
      beginTrail(false,true);deck.forEach(()=>answerTrail(true));
      checkTrail(supplyBook().count===deck.length,'duplicate reward');
      renderTrail(2);beginTrail(false);answerTrail(true);
      return {scopes:72,remaining:trailGroup.length-1};
    }"""))
    p.reload(timeout=90000)
    p.wait_for_selector("#home.active")
    p.click('[data-subject=math]')
    assert p.evaluate("()=>{beginTrail(false);return trailIndex===2&&testQueue.length===trailStages[2].length-1}")
    assert not errors,errors
    b.close()
http.shutdown()
