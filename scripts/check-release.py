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
    t.locator('#parentScreen button').filter(has_text='针对练习').first.click()
    assert t.evaluate("curSubject==='math'&&testQueue.length>0&&testQueue.every(x=>inScope(x.q))")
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
