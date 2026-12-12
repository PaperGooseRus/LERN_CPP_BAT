import pathlib, sys, tempfile, unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'build/tools'))
import quality
class QualityTests(unittest.TestCase):
    def test_compare(self):
        self.assertEqual(quality.compare({'a':'1','b':'2'},{'a':'3','c':'4'}),{'missing':['b'],'added':['c'],'changed':['a']})
    def test_baseline(self):
        with tempfile.TemporaryDirectory() as d:
            r=pathlib.Path(d); (r/'build').mkdir(); (r/'main.cpp').write_text('a'); (r/'build/.venv').mkdir(); (r/'build/.venv/x.py').write_text('ignored')
            self.assertIsNone(quality.verify(r)); quality.baseline(r)
            self.assertFalse(any(quality.verify(r).values())); (r/'main.cpp').write_text('b'); self.assertEqual(quality.verify(r)['changed'],['main.cpp'])
    def test_structure(self):
        with tempfile.TemporaryDirectory() as d: self.assertIn('main.cpp',quality.structure(pathlib.Path(d)))
if __name__=='__main__': unittest.main()
