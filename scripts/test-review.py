import runpy, unittest
from pathlib import Path
m=runpy.run_path(str(Path(__file__).with_name('content-review.py')))
assess=m['assess']
key='Q/math/1'
old={'q':'1 + 1','answer':2,'grade':1,'explain':'加法'}
base={key:m['digest'](old)}
def decision(item, status='approved'):
    return dict(id=key,version=m['digest'](item),status=status,reviewer='测试',evidence='测试用例模拟依据',note='测试用例模拟结论',date='2026-01-01')
class Test(unittest.TestCase):
    def state(self,item,*records):
        return assess({key:item},base,records)[0]['state']
    def test_baseline(self):
        self.assertEqual(self.state(old),'存量待审')
    def test_change_invalidates(self):
        for k in old:
            changed={**old,k:'changed'}
            self.assertEqual(self.state(changed,decision(old)),'变更待审')
            self.assertEqual(self.state(changed,decision(changed)),'已复核')
    def test_new(self):
        self.assertEqual(assess({key:old},{},[])[0]['state'],'新增待审')
    def test_reject(self):
        self.assertEqual(self.state(old,decision(old),decision(old,'rejected')),'已驳回')
    def test_missing(self):
        self.assertEqual(assess({},base,[])[0]['state'],'题号缺失')
    def test_fake(self):
        for k in ['evidence','note','reviewer','date','status','version']:
            with self.assertRaises(ValueError):self.state(old,{**decision(old),k:''})
if __name__=='__main__':unittest.main()
