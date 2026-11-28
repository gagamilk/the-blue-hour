import unittest,tempfile,shutil,json,datetime as dt,subprocess,sys
from pathlib import Path
import publish as p
class Tests(unittest.TestCase):
    def test_source_annotations(self):
        r={'output':[{'type':'message','content':[{'type':'output_text','text':'Example','annotations':[{'type':'url_citation','url':'https://www.cdc.gov/niosh/','title':'NIOSH'},{'type':'url_citation','url':'javascript:bad','title':'bad'}]}]}]}
        self.assertEqual(list(p.research_sources(r)),['S1'])
    def test_assembly(self):
        seed=json.loads((p.DATA/'seed.json').read_text())[0]
        d={k:seed[k] for k in ('title','dek','palette','colorName','word','wordMeaning','closing','challenge','moon')};d['song']={**seed['song'],'source_id':'S1'}
        d['sections']=[{**s,'source_ids':['S1'],'field_application':'Practice','crew_question':'Question?','leadership_lens':'Review'} for s in seed['sections']]
        src={'S1':{'url':'https://www.cdc.gov/niosh/','title':'Example test source'}}
        out=p.assemble(d,src,dt.date(2026,11,26),3,mode='test');self.assertEqual(len(out['sections']),10);self.assertEqual(len(out['sections'][7]['fieldNotes']),3);self.assertTrue(out['song']['url'].startswith('https://music.apple.com/'))
        d['sections'][0]['source_ids']=['invented'];self.assertRaises(ValueError,p.assemble,d,src,dt.date(2026,11,26),3,'test')
        d['sections'][0]['source_ids']=['S1'];d['palette'][0]='not a color';self.assertRaises(ValueError,p.assemble,d,src,dt.date(2026,11,26),3,'test')
    def test_offline_pipeline(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);(root/'data').mkdir();(root/'public').mkdir();shutil.copy(p.DATA/'seed.json',root/'data/seed.json');shutil.copy(p.ROOT/'publish.py',root/'publish.py');shutil.copy(p.ROOT/'remove_demo.py',root/'remove_demo.py')
            cmd=[sys.executable,str(root/'publish.py'),'--demo','--date','2026-11-26']
            subprocess.run(cmd,check=True,capture_output=True);s=(root/'public/editions.js').read_text();self.assertIn('Offline test',s);self.assertIn('2026-11-25',s)
            r=subprocess.run(cmd,check=True,capture_output=True,text=True);self.assertIn('already exists',r.stdout);self.assertEqual((root/'public/editions.js').read_text(),s)
            subprocess.run([sys.executable,str(root/'remove_demo.py'),'2026-11-26'],check=True,capture_output=True);self.assertNotIn('Offline test',(root/'public/editions.js').read_text())
if __name__=='__main__':unittest.main()
