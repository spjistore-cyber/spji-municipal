import unittest, hashlib, fitz
from map_agents import map_inventory,map_records
class MapTests(unittest.TestCase):
 def test_map(self):
  d=fitz.open();p=d.new_page(width=100,height=100);p.draw_rect(p.rect,color=None,fill=(1,0,0));raw=d.tobytes();d.close()
  profile=dict(sha256=hashlib.sha256(raw).hexdigest(),page=1,code_insee='95280',valid_from='2027-01-01',valid_until='2027-12-31',controls=[dict(pixel=[x,y],lonlat=[x/100,y/100]) for x,y in [(10,10),(90,10),(10,90),(90,90)]],addresses=[dict(code_insee='95280',rue='Rue Test',numero='1',lonlat=[.5,.5])],sectors=[dict(rgb=[255,0,0],events=[dict(type_bac='Emballages',couleur='jaune',dates=['2027-01-05'])])])
  self.assertTrue(map_inventory(raw)[0]['color_candidates']);self.assertEqual(len(map_records(raw,profile,'https://example.org/a.pdf')),1)
  self.assertEqual(map_records(raw,{**profile,'sha256':'bad'},'https://example.org/a.pdf'),[])
  profile['sectors']*=2;self.assertEqual(map_records(raw,profile,'https://example.org/a.pdf'),[])
