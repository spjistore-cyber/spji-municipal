import unittest
from annual import calendar,read,discover
from goussainville import GREEN,schedules

def fixture(days):
    rows=['DÉCHETS VÉGÉTAUX >JEUDI<']
    for i,cells in enumerate(zip(*(m.split()+['/']*5 for m in days.split(';')))):
        if i==5: break
        dx=' '.join('28'+' 0'*(len(c)-1) if j else '0' for j,c in enumerate(cells))
        rows.append(f'<text class="ff3 fc4" transform="matrix(1.66 0 0 1.66 230 {756+48.5*i})" dx="{dx}">{"".join(cells)}</text>')
    return ''.join(rows)

class Editions(unittest.TestCase):
    def test_calendar(self):
        self.assertEqual(calendar(fixture(GREEN[2027]),2027),GREEN[2027])

    def test_reject(self):
        with self.assertRaises(ValueError): calendar(fixture(GREEN[2027]),2028)
        with self.assertRaises(ValueError): calendar(fixture(GREEN[2027]).replace('JEUDI','LUNDI'),2027)
        with self.assertRaises(ValueError): read('https://example.org/005578286000000000000')
        with self.assertRaises(ValueError): discover(lambda *_:b'[]')

    def test_leap_year(self):
        s=schedules({2028:'6;3;2;6;4;1;6;3;7;5;2;7'})
        self.assertIn('2028-02-29',s['weekly'][6])
        self.assertEqual(s['green'][-1],'2028-12-07')
