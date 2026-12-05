"""Bounded regression tests for conditional v4 pixel QA; no video approval is produced."""
import copy,sys,unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import showcase_qa as q

class ConditionalPixelTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  yy,xx=np.indices((480,270));rgb=np.stack([(xx*3+yy)%230+10,(xx+yy*2)%230+10,(xx*2+yy*3)%230+10],axis=2).astype(np.uint8)
  cls.source=np.broadcast_to(rgb,(212,480,270,3)).copy()
  cls.plan={'showcase':{'from':60,'duration':84},'scenes':[{'cueFrom':2,'cueDuration':24,'box':q.AUXILIARY_ROI},{'cueFrom':30,'cueDuration':28,'box':q.AUXILIARY_ROI},{'cueFrom':64,'cueDuration':53,'box':q.AUXILIARY_ROI},{'cueFrom':132,'cueDuration':70,'box':q.AUXILIARY_ROI}]}
 def measure(self,actual):
  with patch.object(q,'validate_plan',return_value=({'pass':True},copy.deepcopy(self.plan))),patch.object(q,'source_reference',return_value=self.source),patch.object(q,'decode_small',return_value=actual):
   return q.hierarchy_validation('unused',Path('unused'),'flat-mg','A',{'frames':212})
 def test_planned_opaque_primary_does_not_trigger_face_fail(self):
  actual=self.source.copy();actual[60:144]=0;r=self.measure(actual)
  self.assertTrue(r['pass']);self.assertEqual(r['presenter_source_pixels']['checked_frames'],128);self.assertEqual(r['presenter_source_pixels']['planned_animation_frames_not_face_compared'],84)
 def test_same_obstruction_in_presenter_segment_fails(self):
  actual=self.source.copy();actual[20,100:132,100:132]=0;r=self.measure(actual)
  self.assertFalse(r['pass']);self.assertEqual(r['presenter_source_pixels']['failed_frames'],[20])
 def test_last_question_is_presenter_after_early_showcase(self):
  actual=self.source.copy();actual[207,80:112,100:132]=0;r=self.measure(actual)
  self.assertFalse(r['pass']);self.assertIn(207,r['presenter_source_pixels']['failed_frames'])

if __name__=='__main__':unittest.main()
