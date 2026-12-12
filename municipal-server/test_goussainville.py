import unittest
from datetime import date
import numpy as np
from goussainville import schedules, classify, generate


class CalendarTests(unittest.TestCase):
    def test_green(self):
        dates = schedules()['green']
        self.assertEqual(sorted(set(dates)), dates)
        self.assertTrue(all(date.fromisoformat(d).weekday()==3 for d in dates))
        self.assertEqual([d for d in dates if d.startswith('2027-07')], ['2027-07-08','2027-07-22'])

    def test_bulky(self):
        groups = schedules()['bulky']
        self.assertEqual(groups[0][0], '2026-01-09')
        self.assertTrue(all(len(g)==12 and g[-1].startswith('2026-12') for g in groups))

    def test_rollover(self):
        dates = schedules()['weekly'][2]
        self.assertIn('2027-01-01', dates)
        self.assertEqual(dates[-1], '2027-12-31')

    def test_reject_ambiguous_and_remote(self):
        d = np.array([[1,2,15,32],[3,30,40,1]])
        self.assertEqual(classify(d,[0,6],np.array([True]*4)), [-1,0,-1,6])

    def test_changed_pdf(self):
        with self.assertRaises(ValueError):
            generate([], b'changed')

    def test_api_unavailable_and_ready(self):
        import server
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        with TemporaryDirectory() as folder, patch.object(server,'ROOT',Path(folder)):
            with self.assertRaises(server.HTTPException) as error:
                server.goussainville_feed()
            self.assertEqual(error.exception.status_code,503)
            (Path(folder)/'95280.json').write_text('{"schema":1}')
            self.assertEqual(server.goussainville_feed(),{'schema':1})

    def test_calendar_replacement(self):
        from monitor import check
        def fake(url,hosts):
            return b'https://www.calameo.com/subscriptions/123' if 'sigidurs' in url else b'{"content":{"list":[]}}'
        with self.assertRaises(ValueError):
            check(fake)

    def test_isolated_point(self):
        from goussainville import crosscheck
        rows=[dict(rue='A',lonlat=[2+i/100000,49]) for i in range(5)]
        self.assertEqual(crosscheck(rows,[1,1,2,1,-1]),[1,1,-1,1,-1])
