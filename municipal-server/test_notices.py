import unittest
from notices import changes,inspect
from goussainville import BULKY

class Reports(unittest.TestCase):
    def setUp(self):
        self.text='ENCOMBRANTS DÉC. '+' '.join(BULKY)+' Attention, la collecte se fera le vendredi 9 janvier 2026 au lieu du jeudi 1er janvier 2026'
    def test_explicit_sector(self):
        self.assertEqual(changes(self.text,2026),[dict(stream='bulky',sector=0,original='2026-01-01',replacement='2026-01-09')])
    def test_no_scope(self):
        self.assertEqual(changes(self.text.split('Attention')[1],2026),[])
    def test_calendar_mismatch(self):
        with self.assertRaises(ValueError): changes(self.text.replace('vendredi','samedi'),2026)
    def test_bad_document(self):
        with self.assertRaises(ValueError): inspect(b'<html>error</html>')
    def test_other_sector(self):
        text=self.text.replace('vendredi 9','jeudi 8')
        self.assertEqual(changes(text,2026)[0]['sector'],1)
