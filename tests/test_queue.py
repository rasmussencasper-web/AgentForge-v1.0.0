import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from task_queue import apply, load, save

class QueueTests(unittest.TestCase):
    def test_dependencies(self):
        q=[]; a=apply(q,'add',title='first'); b=apply(q,'add',title='second',deps=[a['id']]);
        self.assertEqual(apply(q,'claim'),a)
        apply(q,'done',task_id=a['id']); self.assertEqual(apply(q,'claim'),b)
    def test_retry_limit(self):
        q=[]; a=apply(q,'add',title='first',limit=2)
        for expected in ('pending','failed'):
            apply(q,'claim'); apply(q,'retry',task_id=a['id']); self.assertEqual(a['status'],expected)
        self.assertIsNone(apply(q,'claim'))
    def test_no_double_claim(self):
        q=[]; apply(q,'add',title='first'); apply(q,'claim')
        with self.assertRaises(ValueError): apply(q,'claim')
    def test_invalid_dependency(self):
        with self.assertRaises(ValueError): apply([],'add',title='x',deps=['missing'])
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'q.json'; q=[]; apply(q,'add',title='first'); save(path,q); self.assertEqual(load(path),q)
    def test_failed_dependency(self):
        q=[]; a=apply(q,'add',title='first'); apply(q,'add',title='second',deps=[a['id']]); apply(q,'claim'); apply(q,'fail',task_id=a['id']); self.assertIsNone(apply(q,'claim'))
    def test_recover(self):
        q=[]; a=apply(q,'add',title='first'); apply(q,'claim'); apply(q,'recover',task_id=a['id']); self.assertEqual(a['status'],'pending')
