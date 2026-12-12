import unittest
from legend_reader import weekday_labels

class Page:
    def get_text(self, mode):
        return {'blocks':[{'lines':[{'spans':[{'text':t}],'bbox':b} for t,b in [
            ('MERCREDI',(1,1,20,10)),('LUNDI & JEUDI',(1,20,30,30)),
            ('Sortir le bac le lundi',(1,40,40,50)),('Rue du Mardi',(1,60,40,70)),
            ('VENDREDI',(101,1,130,10))]]}]}

class LegendTests(unittest.TestCase):
    def test_exact_days(self):
        self.assertEqual([x['weekdays'] for x in weekday_labels(Page(),(0,0,100,100))],[[2],[0,3]])
    def test_other_region(self):
        self.assertEqual([x['weekdays'] for x in weekday_labels(Page(),(100,0,200,100))],[[4]])
