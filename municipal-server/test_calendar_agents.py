import unittest
from calendar_agents import read_agent,validation_agent
class AgentTests(unittest.TestCase):
 def test_explicit(self):
  rows=read_agent([{'page':1,'text':'Rue Test | TOUS | Emballages | jaune | 2027-01-05,2027-01-12'}],'95280',2027,'https://example.org/a.pdf');self.assertEqual(len(rows),1);self.assertEqual(rows[0]['dates'][0],'2027-01-05')
 def test_unknown(self):
  self.assertEqual(read_agent([{'page':1,'text':'Secteur rouge mardi'}],'95280',2027,'https://example.org/a.pdf'),[])
 def test_conflict(self):
  r=dict(code_insee='95280',rue='Rue Test',numero=None,type_bac='bac',valid_from='2027-01-01',dates=['2027-01-01'],couleur='jaune');self.assertEqual(validation_agent([r,{**r,'dates':['2027-01-02']}]),[])
