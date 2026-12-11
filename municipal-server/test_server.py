import unittest, fitz
from server import extract_pdf, valid_records
class Tests(unittest.TestCase):
 def test_pdf(self):
  d=fitz.open(); p=d.new_page(); p.insert_text((30,40),'Calendrier 2027 '+ 'collecte municipale '*8); raw=d.tobytes(); d.close(); self.assertIn('2027',extract_pdf(raw)[0]['text'])
 def test_scope(self):
  with self.assertRaises(ValueError): valid_records({'schema':1,'records':[{'code_insee':'95280'}]})
 def test_dates(self):
  r={'code_insee':'95280','rue':'Test','scope':'street','source':'https://example.org','valid_from':'2027-01-01','valid_until':'2027-12-31','dates':['2027-01-02']}; self.assertEqual(valid_records({'schema':1,'records':[r]}),[r]); r['dates']=['2027-02-30']; self.assertRaises(ValueError,valid_records,{'schema':1,'records':[r]})
if __name__=='__main__': unittest.main()
