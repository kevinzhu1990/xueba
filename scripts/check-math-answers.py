"""Run from the repository root with python3 scripts/check-math-answers.py."""
from pathlib import Path
from functools import partial
from threading import Thread
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright
from fractions import Fraction
from math import ceil, gcd, lcm
import re


def questions():
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    root = Path(__file__).resolve().parents[1]
    ThreadingHTTPServer.request_queue_size = 64
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(root)))
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel="chrome")
            page = browser.new_page()
            page.goto(f"http://127.0.0.1:{server.server_port}/")
            return page.evaluate("""() => {
                if (!XUEBA_RUNTIME_STATUS.ready) throw Error('题库加载失败');
                return ['math','olympiad'].flatMap(k=>DATA[k].questions
                    .filter(q=>q.sameAs==null && (!q.retired || q.retired==='口算专项'))
                    .map(({id,q,o,a,explain,retired})=>[id,q,o,a,explain,retired]));
            }""")
    finally:
        server.shutdown()
        server.server_close()


# Independent worked results for individual word problems. These are regression
# fixtures, not an automatic interpretation of the wording. Recheck after edits.

F = Fraction
PI = F("3.14")
CASES = {}


def series(prefix, start, answers):
    for i, result in enumerate(answers, start):
        CASES[prefix + str(i)] = result


series("math-", 3, [4+3+1, 9+5, 8-3, 10-3, "☆☆★"[(10-1)%3], 5-2, 3*2, 1+1, "○"])
series("math-", 622, [
    12-5+3, 8+6, 15-4, 9-4-1, 2*7, 3, 20-8, 3*4, F(24,6),
    F(18,3), 4*5, F(36,6), 2*(8+3), 7*4, F(45,5), 60*2, 12*5,
    F(72,9), F(27,3), 50-18, 28+35, F(15,3), F(48,4), 40-18,
    90-37, 9**2, F(36,4), 40-10, 6*2, 24*2, 5**2, 6,
])
series("harbor-math-", 0, [
    F("2.5")*3, 5*3*2, F(1,2)+F(1,4), gcd(18,12), F("4.8")/6, "x − 8 = 17",
    F(5,25), PI*3**2, F(10000*2,100), 30*F(2,5), 3/F(3,4), 12*5,
])
series("course-math-", 1, [
    15-12*F(".85"), ceil(F("18.5")/F("1.2")), F("7.5")//F(".8"), lcm(6,8),
    gcd(36,24), 1-F(1,3)-F(1,4), F(56-8,3), 39-F(39-3,3),
    8*5+2*3*(8+5), 60*2, F(50*20*30,1000), F((6+10)*4,2),
    F(48*2,12), 5-3, "小安" if F(2,3)>F(3,5) else "小米", F(180,9),
    150*F(8,10)-10, F(20,80), 96/F(80,100), 100*F(110,100)*F(90,100),
    750*F(4,5), F(6*100000,200000), F(4*15,6), F(196*3,84),
    PI*40*2, PI*(5**2-3**2), PI*10*12, F(15*3,3), 1/(F(1,6)+F(1,3)),
    75/(1-F(3,8)), 240*(1-F(45+20,100)), 3+1,
])
series("course-olympiad-", 1, ["蓝", 2+2+1, 2+4, "小鹿", "黄杯里", 3*2-1])
for semester, answers in {
    "1-1": [3+4,9-2,10-6,8-5],
    "1-2": [30+20,26-6,43+5,57-30],
    "2-1": [4*5,7*3-1,4*6+2,8*6],
    "2-2": [F(35,5),F(42,6),F(32,8),F(25+2,3)],
    "3-1": [4*126,350*6,8*32-200,205*3],
    "3-2": [9*6,8**2*4,F(72,8),12*5-18],
    "4-1": [26*108,125*24,32*115+20,10000-198*50],
    "4-2": [F(86+92+98,3),F(156,4),F(25*3+45,4),48*3-44-50],
    "5-1": [F("6.8")*F("1.5"),18/F("2.5"),F(".35")*8+F("1.2"),ceil(F("3.2")/F(".45")),
            32+14-9,F(38-6,4),16*3,(F(54,2)-5)/2],
    "5-2": [gcd(28,42),lcm(12,18),next(i for i in range(31,50) if i%lcm(6,8)==0),
            sum(24%i==0 for i in range(2,24)),4**3,F(80,8*5),10*6*4-3**3,F(12*8*6,2**3)],
    "6-1": [30*F(2,5),F(18,7-4)*(7+4),F(50,2*(3+2))**2*3*2,F(72,2+3+4)*(3-2),
            F(250-15,250),140/F(35,100),F(8-6,8),40*F(115,100)],
    "6-2": [F("1.5")*12/2,F(16*500,100),F(45*20,60),F(12*14,8),
            PI*4**2*10,F(90*3,30),F(18,3),F("1.2")*F(".5")*10],
}.items():
    series("term-math-"+semester+"-", 0, answers)


def solution(key, prompt):
    if key in CASES:
        return CASES[key]
    ns = [int(n) for n in re.findall(r"\d+", prompt)]
    if prompt=="2.5 × 4 = ?":
        return F("2.5")*4
    if re.fullmatch(r"\d+\s*[+×÷-]\s*\d+\s*=\s*[？?]", prompt):
        a, b = ns
        if "+" in prompt:
            return a+b
        if "-" in prompt:
            return a-b
        return a*b if "×" in prompt else F(a,b)
    if prompt.startswith("找规律") and len(set(b-a for a,b in zip(ns,ns[1:]))) == 1:
        return ns[-1]*2-ns[-2]
    if "哪个大" in prompt:
        return max(ns)
    if "的余数" in prompt:
        return ns[0]%ns[1]
    if "正方形" in prompt and len(ns)==1 and "边长" in prompt:
        return ns[0]*4 if "周长" in prompt else ns[0]**2
    if "两次数学练习" in prompt:
        return F(sum(ns[-2:]),2)
    if "最适合怎样算" in prompt:
        return sum(ns)
    if "前面" in prompt and "后面" in prompt:
        return sum(ns)+1
    if "两端都种树" in prompt:
        return ns[0]+1
    if "颜色是什么" in prompt:
        cycle = re.findall("[红黄蓝绿]", prompt)
        return cycle[(ns[0]-1)%len(cycle)]
    if "兔有几只" in prompt:
        total, legs = ns
        if "比实际少" in prompt:
            legs += total*2
        return next(r for r in range(total+1) if 4*r+2*(total-r)==legs)
    if "一共有多少条腿" in prompt:
        return ns[0]*2+ns[1]*4
    if "用火柴棒" in prompt:
        return ns[0]*2+ns[0]+1
    if key.startswith(("v2-olympiad-age-", "v2-olympiad-profit-", "v2-olympiad-logic-")):
        return sum(ns)
    if key.startswith(("v2-math-word-", "v2-math-mul-")):
        return ns[0]*ns[1]
    if key.startswith("v2-math-div-"):
        return F(*ns)
    if key.startswith("v2-math-perimeter-"):
        return 2*sum(ns)
    if key.startswith("v2-math-fraction-"):
        return F(ns[1],ns[0])
    fixed = {
        "math-大数的认识": "五百零八万", "math-四则混合运算": F(96,4+8)*3,
        "math-运算律": 25*48, "math-平均数": F(80+90+85+95,4), "math-角的度量": "钝角",
        "math-平行与垂直": "垂直", "math-组合图形": 12*8-3**2,
        "math-多步骤应用题": 18*6+42, "math-行程启蒙": 65*12,
        "math-五年级衔接": lcm(6,9), "math-综合挑战-甲乙": F(72,4),
        "math-综合挑战-一个数": F(100,4)-15, "olympiad-逆推问题": F(30-6,3),
        "olympiad-最不利原则": 2+1,
    }
    return next((value for prefix,value in fixed.items() if key.startswith(prefix)),None)


def value(option):
    s = str(option).replace(" ","")
    m = re.fullmatch(r"(-?\d+(?:[./]\d+)?)(%|[\u4e00-\u9fff]*)",s)
    if m:
        return F(m[1]) / (100 if m[2]=="%" else 1)
    m = re.fullmatch(r"(\d+)×(\d+)(?:\+(\d+))?",s)
    if m:
        return int(m[1])*int(m[2])+int(m[3] or 0)
    if s=="25×(50-2)":
        return 25*(50-2)
    return option


if __name__ == "__main__":
    rows = questions()
    errors = 0
    for key, prompt, options, answer, explanation, retired in rows:
        expected = solution(key,prompt)
        matches = [i for i,opt in enumerate(options) if value(opt)==expected]
        if expected is None or matches != [answer]:
            print(key, prompt, options, "标答",options[answer],"验算",expected)
            errors += 1
    print("常规",sum(not row[-1] for row in rows),"口算",sum(bool(row[-1]) for row in rows),
          "未覆盖或不符",errors)
    raise SystemExit(bool(errors or not rows))
