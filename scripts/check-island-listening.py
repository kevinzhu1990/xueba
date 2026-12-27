"""Exercise the shipped word picker in an isolated browser, without any account."""
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
html = (root / 'english/index.html').read_text()
anchor = 'const target=i=>course?yue(i):en(i);'
assert html.count(anchor)==1
# Expose the private picker only in this test page. Production does not expose it.
probe = r"""
window.checkListening = () => {
 const examples = ['two','too','to','sea','see','sun','son','right','write'];
 const known = examples.map(x=>findTerm.get(x));
 if(known.some(i=>i==null))throw Error('missing example');
 for(const lang of [0,1]){
   course=lang;
   for(let i=0;i<WORD_COUNT;i++){
     const ids=alternatives(i,1,{ids:known});
     const labels=ids.map(cn);
     if(ids.length!==3||!ids.includes(i)||new Set(labels).size!==3)throw Error('options '+i);
     const sounds=ids.map(n=>soundGroups.get(en(n).toLowerCase())??en(n).toLowerCase());
     if(!course&&new Set(sounds).size!==3)throw Error('homophone '+i);
     if(course&&new Set(ids.map(yue)).size!==3)throw Error('Yue '+i);
   }
 }
 course=0;
 for(const word of examples){
   const i=findTerm.get(word),other=known.filter(n=>n!==i&&soundGroups.get(en(n).toLowerCase())===soundGroups.get(word));
   const ids=alternatives(i,1,{ids:[i,...other]});
   if(!other.length||ids.length!==3||other.some(n=>ids.includes(n)))throw Error('custom '+word);
 }
 return WORD_COUNT;
};
"""
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome')
    tab=browser.new_page()
    url='https://test.invalid/english/'
    def serve(route):
        if route.request.url==url:
            route.fulfill(content_type='text/html; charset=UTF-8',body=html.replace(anchor,anchor+probe))
        else:
            route.abort()
    tab.route('**/*',serve)
    tab.goto(url,wait_until='domcontentloaded')
    print('English and Cantonese listening options per language',tab.evaluate('window.checkListening()'))
    browser.close()
