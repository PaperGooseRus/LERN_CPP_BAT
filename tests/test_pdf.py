import sys, tempfile, unittest, re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'build/tools'))
from pdf_report import write_pdf
class PDFTests(unittest.TestCase):
    def test_xref_and_pages(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'report.pdf'; write_pdf(p,[('Test','Ошибка (x) \\ '+ '\nline'*120)])
            b=p.read_bytes(); start=int(re.search(rb'startxref\n(\d+)',b)[1]); self.assertEqual(b[start:start+4],b'xref')
            for i,offset in enumerate(re.findall(rb'^(\d{10}) 00000 n ',b,re.M),1): self.assertTrue(b[int(offset):].startswith(f'{i} 0 obj'.encode()))
            self.assertIn(b'/Count 3',b); self.assertIn(b'\\\\u041e',b)
