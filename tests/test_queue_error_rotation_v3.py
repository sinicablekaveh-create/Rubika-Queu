from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]
JOB=(ROOT/"app/src/main/java/ir/sinicable/rubikaqueue/JobStore.java").read_text()
SERVICES=[(ROOT/f"app/src/main/java/ir/sinicable/rubikaqueue/QueueService{suffix}.java").read_text() for suffix in ("","2","3")]
class QueueErrorRotationV3(unittest.TestCase):
 def test_job_store_picks_next_due_recipient(self):
  self.assertIn('row.optLong("not_before",0)<=now',JOB)
  self.assertIn('public static long nextPendingAt(JSONObject job)',JOB)
 def test_failed_contact_is_moved_with_metadata_to_tail(self):
  self.assertIn('JSONObject failed=rows.getJSONObject(index)',JOB)
  self.assertIn('reordered.put(failed)',JOB)
  for source in SERVICES:
   self.assertIn('JobStore.moveToTail(job,n)',source)
   self.assertIn('current.put("last_error_at",System.currentTimeMillis())',source)
 def test_pre_dispatch_retry_is_recipient_local(self):
  for source in SERVICES:
   self.assertIn('current.put("not_before",System.currentTimeMillis()+delay)',source)
   self.assertIn('current.put("status","pending")',source)
   self.assertIn('JobStore.nextPendingAt(job)',source)
   self.assertNotIn('تلاش "+rowRetry+" از ۵',source)
 def test_uncertain_send_is_never_retried_and_is_rotated(self):
  for source in SERVICES:
   self.assertIn('current.put("status","uncertain")',source)
   marker='current.put("status","uncertain")'
   block=source[source.index(marker):source.index('dispatch=false;',source.index(marker))]
   self.assertIn('JobStore.moveToTail(job,n)',block)
 def test_global_rate_limit_remains_a_global_pause(self):
  for source in SERVICES:
   self.assertIn('if(rate(c))',source)
   self.assertIn('job.put("next_retry_time",System.currentTimeMillis()+delay)',source)
if __name__=="__main__": unittest.main(verbosity=2)
