import unittest
from auto_calibration import propose

class CalibrationTests(unittest.TestCase):
 def test_affine(self):
  streets=[]; labels=[]
  for i in range(12):
   x,y=i%4,i//4
   streets.append({'rue':f'Rue {i}','lonlat':[2+x*.001,49+y*.001]})
   u,v=100+20*x+3*y,200-4*x+30*y
   labels.append({'text':f'Rue {i}','box':[u-1,v-1,u+1,v+1]})
  result=propose(labels,streets)
  self.assertIsNotNone(result)
  self.assertFalse(result['reviewed'])
  self.assertLess(result['max_holdout_error'],.001)
  self.assertEqual(result,propose(labels[::-1],streets[::-1]))
 def test_insufficient(self):
  self.assertIsNone(propose([],[]))
 def test_collinear(self):
  streets=[{'rue':str(i),'lonlat':[i,i]} for i in range(10)]
  labels=[{'text':str(i),'box':[i,i,i+1,i+1]} for i in range(10)]
  self.assertIsNone(propose(labels,streets))
