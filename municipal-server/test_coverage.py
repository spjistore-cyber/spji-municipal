import unittest,json
from municipal_coverage import DEPTS,directory,status,candidates
class Coverage(unittest.TestCase):
 def test_directory(self):
  def fetch(u):
   d=u.split('/')[4]; return json.dumps([{'code':d+'001'[:5-len(d)],'nom':'Test'}])
  rows,failed=directory(fetch); self.assertEqual({r['department'] for r in rows.values()},set(DEPTS)); self.assertFalse(failed); self.assertEqual(status(rows,[])['95']['parking_records'],0)
 def test_candidates_not_verified(self):
  rows=candidates('Test',lambda u:json.dumps({'data':[{'title':'test','organization':{'badges':[{'kind':'public-service'}]}}]})); self.assertEqual(len(rows),2); self.assertTrue(all(r['status']=='candidate' for r in rows))
