from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'app/src/main/java/ir/sinicable/rubikaqueue'
class QueueSuccessPersistGuard(unittest.TestCase):
    def test_confirmed_delivery_is_separate_from_dispatch_state(self):
        for suffix in ('','2','3'):
            source=(BASE/f'QueueService{suffix}.java').read_text()
            self.assertIn('boolean deliveryConfirmed=false;',source)
            self.assertIn('deliveryConfirmed=true;',source)
            self.assertIn('if(deliveryConfirmed){',source)
    def test_confirmed_delivery_is_persisted_before_continuing(self):
        for suffix,slot in (('','JobStore.save(this,job);'),('2','JobStore.save(this,2,job);'),('3','JobStore.save(this,3,job);')):
            source=(BASE/f'QueueService{suffix}.java').read_text()
            block=source[source.index('if(deliveryConfirmed){'):source.index('if(dispatch){',source.index('if(deliveryConfirmed){'))]
            self.assertIn('JobStore.recordSuccess(current,confirmedMessageId',block)
            self.assertIn(slot,block)
            self.assertIn('throw new FatalQueueException',block)
            self.assertIn('continue;',block)
    def test_ambiguous_dispatch_remains_non_retryable(self):
        for suffix in ('','2','3'):
            source=(BASE/f'QueueService{suffix}.java').read_text()
            marker='if(dispatch){'
            block=source[source.index(marker):source.index('boolean permanent=',source.index(marker))]
            self.assertIn('current.put("status","uncertain")',block)
            self.assertIn('JobStore.moveToTail(job,n)',block)
if __name__=='__main__': unittest.main(verbosity=2)
