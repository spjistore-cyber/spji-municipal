import unittest
from datetime import datetime,timezone,timedelta
from feed_guard import check_feed, check_rows
from goussainville import schedules, PDF, BOOK


class FeedTests(unittest.TestCase):
    def setUp(self):
        self.now=datetime(2026,12,12,tzinfo=timezone.utc)
        self.rows=[[str(i),1,6,0,2.47,49.03] for i in range(6100)]
        self.payload=dict(code='95280',schema=2,generated=self.now.isoformat(),sources=[PDF,BOOK],
                          validUntil='2027-12-31',addresses=self.rows,**schedules())

    def test_complete(self):
        self.assertEqual(check_feed(self.payload,self.now),[6100]*3)

    def test_bad_values(self):
        for col,val in [(0,'1'),(1,6),(2,5),(3,True),(4,float('nan')),(5,0)]:
            old=self.rows[0][col]
            self.rows[0][col]=val
            with self.assertRaises(ValueError):
                check_rows(self.rows)
            self.rows[0][col]=old

    def test_stale(self):
        with self.assertRaises(ValueError):
            check_feed(self.payload,self.now+timedelta(days=1))

    def test_expired(self):
        now=datetime(2028,1,1,tzinfo=timezone.utc)
        self.payload['generated']=now.isoformat()
        with self.assertRaises(ValueError):
            check_feed(self.payload,now)

    def test_missing_event(self):
        self.payload['green'].pop()
        with self.assertRaises(ValueError):
            check_feed(self.payload,self.now)

    def test_coverage_loss(self):
        for r in self.rows[:2200]:
            r[1]=-1
        with self.assertRaises(ValueError):
            check_rows(self.rows)
