"""Run locally or against the published Pages URL, using a disposable guest profile."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
base=sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parents[1].as_uri()+'/'
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome')
    t=b.new_page(viewport={'width':375,'height':812})
    t.set_default_timeout(9000)
    errors=[]
    t.on('pageerror',lambda e:errors.append(str(e)))
    t.goto(base+'index.html',wait_until='domcontentloaded',timeout=90000)
    t.click('.auth-card .sun')
    print(t.evaluate("""()=>{
      const samples=[];
      for(const date of ['2026-01-01','2026-01-08'])for(let i=0;i<3;i++)
        samples.push({subject:'math',tags:['加法'],date,createdAt:date,questionId:'q'+i,isCorrect:date==='2026-01-08'&&i<2});
      const duplicate={...samples[5],isCorrect:true,createdAt:'2026-01-09',date:'2026-01-09'};
      const report=skillComparison([duplicate,...samples,{...duplicate,subject:'english'}],'2026-01-14');
      if(report.weak.length!==1||report.better[0]?.change!==67||report.weak[0].now.n!==3)throw Error('period comparison');
      if(skillComparison(samples,'2026-01-15').comparable)throw Error('expired record');
      const days=Array.from({length:7},(_,i)=>({date:'01-0'+(i+1),n:0,hits:0,rate:'—'}));
      if(weeklyView([],days).includes('<svg'))throw Error('empty chart');
      days[0]={date:'01-01',n:1,hits:0,rate:'0%'};
      days[2]={date:'01-03',n:3,hits:3,rate:'100%'};
      const sample=weeklyView(report.skills,days);
      if(!sample.includes('75%')||sample.includes('<line ')||!sample.includes('样本不足'))throw Error('weekly chart');
      const link=window.XUEBA_COURSE_LINK;
      const {total,linked,unclassified}=link.coverage;
      if(!linked||linked+unclassified!==total)throw Error('link count');
      const item=unmasteredItems('math','all').find(x=>x.q.tags?.length);
      const q=item.q;
      for(let i=0;i<3;i++)recordAnswerMeta(q,false);
      if(!getWeakTags(3,'math').length||getWeakTags(3,'english').length)throw Error('subject scope');
      openParentDashboard();
      if(weekPractice().length!==7)throw Error('trend');
      return {total,linked,unclassified};
    }"""))
    assert '明天优先复习' in t.inner_text('#insights')
    assert t.locator('#insights').evaluate('el=>el.scrollWidth<=el.clientWidth+1')
    t.locator('#parentScreen button').filter(has_text='针对练习').first.click()
    assert t.evaluate("curSubject==='math'&&testQueue.length>0&&testQueue.every(x=>inScope(x.q))")
    def answer(hit):
        t.evaluate('''hit=>{
          const q=testQueue[testIdx].q;
          const buttons=Array.from(document.querySelectorAll('#qOptions .opt'));
          buttons.find(b=>(b.textContent===String(q.o[q.a]))===hit).click();
          clearAutoNextTimers();
        }''',hit)
        t.click('#qNext')
    first=t.evaluate('testQueue[0].i')
    count=t.evaluate('testQueue.length')
    for pos in range(count):answer(pos!=0)
    assert t.locator('.focus-note').count()==1
    t.click('.focus-note summary')
    assert '正确答案' in t.inner_text('.focus-note')
    t.click('#focus-retry')
    assert t.evaluate('testQueue.map(x=>x.i)')==[first]
    answer(True)
    assert '都订正了' in t.inner_text('#focus-summary')
    assert t.evaluate('store.wrong.math.includes('+str(first)+')')
    t.click('#focus-report')
    assert t.locator('#parentScreen').is_visible()
    t.evaluate('''()=>{
      const now=Date.now();
      const past=(seconds,wrongs,rightStreak)=>({updatedAt:new Date(now-1000*seconds).toISOString(),wrongs,rightStreak});
      const records=Array.from({length:8},(_,i)=>({questionId:i,isCorrect:true,usedSeconds:5}));
      if(reviewSignals(records.slice(0,7))(0))throw Error('cold start');
      const slow=reviewSignals([...records,{questionId:9,isCorrect:true,usedSeconds:30}]);
      if(!slow(9)||slow(1))throw Error('timing');
      const ranks=[[599,2,0,5],[600,2,0,0],[601,1,0,1],[86400,0,1,2],[86400,0,2,3],[259200,0,2,2],[604800,0,3,2],[1209600,0,4,2]];
      for(const [age,w,n,expected] of ranks)if(reviewPriority(past(age,w,n),true,now)!==expected)throw Error('review interval');
      const x=unmasteredItems('math','all')[0];
      store.qstats.math[x.i]=past(601,3,0);
      store.days[todayKey()].attempts=9;
      startTodayLearning();
      if(curSubject!=='math'||testQueue.length!==1||testQueue[0].i!==x.i||!inScope(x.q))throw Error('daily queue');
    }''')
    assert '易错题回顾' in t.inner_text('#qType')
    answer(True)
    assert '本轮复习了 1 道题' in t.inner_text('#resultCard')
    t.evaluate('openParentDashboard()')
    assert t.locator('#insights svg').count()==1
    t.locator('.heat summary').first.click()
    assert t.locator('.heat[open]').count()==1
    assert t.locator('#insights').evaluate('el=>el.scrollWidth<=el.clientWidth+1')
    t.goto(base+'english/index.html',wait_until='domcontentloaded',timeout=90000)
    t.click('.pet-entry')
    t.click('[data-pet=nursery]')
    assert t.locator('[data-town=hatch]').count()==3
    t.evaluate('()=>{for(let i=0;i<3;i++)petHome.learn(i)}')
    t.click('[data-town=pet]')
    t.click('[data-pet=nursery]')
    t.click('[data-town=hatch][data-index="0"]')
    t.click('[data-town=village]')
    t.click('[data-town=place][data-index="3"]')
    t.reload(wait_until='domcontentloaded')
    assert t.evaluate('town.data().guest===1 && town.data().garden.includes(3)')
    assert not errors,errors[:2]
    print('guest practice, companion and garden passed')
    b.close()
