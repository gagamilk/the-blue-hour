import tempfile, shutil, subprocess, sys, unittest, json, datetime as dt
from pathlib import Path
import publish as p
from cloud_check import check

class CloudTests(unittest.TestCase):
    def test_fresh_runner_preserves_archive_and_refuses_demo(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); shutil.copytree(p.DATA,root/'data',ignore=shutil.ignore_patterns('*.sqlite3*')); shutil.copytree(p.PUBLIC,root/'public')
            for f in ('publish.py','remove_demo.py'): shutil.copy(p.ROOT/f,root/f)
            cmd=[sys.executable,str(root/'publish.py')]; archive=root/'data/archive.json'; public=root/'public'
            subprocess.run(cmd+['--export'],check=True,capture_output=True)
            self.assertGreaterEqual(check(archive,public),2)
            original=archive.read_bytes(); js=(public/'editions.js').read_bytes()
            # A fresh runner has no SQLite database; reconstruct from committed archive.
            (root/'data/editions.sqlite3').unlink()
            subprocess.run(cmd+['--export'],check=True,capture_output=True)
            self.assertEqual(archive.read_bytes(),original)
            self.assertEqual((public/'editions.js').read_bytes(),js)
            # Simulate an unavailable API. No archive changes allowed.
            import os
            env={**os.environ,'OPENAI_API_KEY':''}
            r=subprocess.run(cmd+['--date','2099-01-01'],env=env,capture_output=True)
            self.assertNotEqual(r.returncode,0); self.assertEqual(archive.read_bytes(),original);self.assertEqual((public/'editions.js').read_bytes(),js)
            # Test a local demo; cloud validation rejects it and a duplicate skips generation.
            subprocess.run(cmd+['--demo','--date','2099-01-01'],check=True,capture_output=True)
            with self.assertRaisesRegex(AssertionError,'Demo'): check(archive,public)
            (root/'data/editions.sqlite3').unlink()
            r=subprocess.run(cmd+['--demo','--date','2099-01-01'],check=True,capture_output=True,text=True)
            self.assertIn('already exists',r.stdout)
            subprocess.run([sys.executable,str(root/'remove_demo.py'),'2099-01-01'],check=True,capture_output=True)
            self.assertEqual(archive.read_bytes(),original);self.assertEqual((public/'editions.js').read_bytes(),js)
            self.assertGreaterEqual(check(archive,public),2)
    def test_hse_source_hostname(self):
        self.assertTrue(p.authoritative_hse('https://www.cdc.gov/niosh/'))
        self.assertFalse(p.authoritative_hse('https://cdc.gov.example.com/'))
        self.assertFalse(p.authoritative_hse('https://example.com/osha.gov'))
    def test_archive_consistency(self):
        self.assertGreaterEqual(check(),2)

if __name__=='__main__': unittest.main()
