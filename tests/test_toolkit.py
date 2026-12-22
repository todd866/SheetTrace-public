import io,subprocess,tempfile,unittest,zipfile
from pathlib import Path
from catalog import inventory
from scaled import score
from scan import runs

class Checks(unittest.TestCase):
    def test_catalog_redaction_and_dedup(self):
        data='{"doi":"10.1234/TEST","authors":"PRIVATE"}\n{"doi":"https://doi.org/10.1234/test","rng_review":{"state":"review"}}\n'
        self.assertEqual(inventory(io.StringIO(data)),dict(rows=2,unique_dois=1,external_review_dois=1))
    def test_scaled(self):
        self.assertEqual(score([(1,2),(3,6),(4,9)]),(2,[True,True,False]))
        with self.assertRaises(ValueError):
            score([(1,float("inf"))])
    def test_sparse_and_formula(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'book.xlsx'
            with zipfile.ZipFile(path,'w') as z:
                xml='<worksheet xmlns="urn:test"><sheetData>'
                for i in range(1,14):
                    formula='<f>1+2</f>' if i==7 else ''
                    xml+=f'<row><c r="A{i}">{formula}<v>{i}.5</v></c></row>'
                z.writestr('xl/worksheets/sheet1.xml',xml+'</sheetData></worksheet>')
            self.assertEqual([r[1] for r in runs(path)],[1,8])
    def test_expected_reuse(self):
        values='\t1\t1.1\t2.2\t3.3\t4.4\t5.5\t6.6\n'
        result=subprocess.check_output(['target/debug/sheettrace'],input='x'+values+'y'+values,text=True)
        self.assertEqual(result,'local_candidate\tx:1\ty:1\nsummary\t2\t1\n')
    def test_links(self):
        from overlap import links
        a={'doi':'10.5555/a','authors':'A;B;B'}
        b={'doi':'10.5555/b','authors':['A','B']}
        self.assertEqual(links([a,b,a]),[('10.5555/a','10.5555/b',2)])
        self.assertFalse(links([a,dict(b,authors=['A'])]))
    def test_summary(self):
        from audit import summarize
        with self.assertRaises(ValueError):
            summarize(['summary\t8\t6'])
        with self.assertRaises(ValueError):
            summarize([])
        result=summarize(['local_candidate\tx:1:C:1\ty:3:D:3','summary\t2\t1'])
        self.assertEqual(result['cross_file'],1)
        self.assertNotIn('x:1',str(result))
    def test_end_to_end(self):
        from demo import make
        from audit import audit
        with tempfile.TemporaryDirectory() as d:
            a,b=Path(d)/'a.xlsx',Path(d)/'b.xlsx'
            make(a,7.5)
            make(b,8.5)
            out=Path(d)/'run'
            result=audit([a,b,a],out)
            self.assertEqual(result,dict(files=2,windows=4,distinct=3,cross_file=1,
                                        same_sheet=0,cross_sheet=0,schema=1))
            with self.assertRaises(FileExistsError):
                audit([a,b],out)
