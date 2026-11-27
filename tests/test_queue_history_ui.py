from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
JAVA=ROOT/'app/src/main/java/ir/sinicable/rubikaqueue'

class QueueHistoryUiTests(unittest.TestCase):
    def test_each_account_has_a_history_entry_point(self):
        ui=(JAVA/'MultiAccountActivity.java').read_text(encoding='utf-8')
        self.assertIn('button(c,"تاریخچه و بررسی خطاهای صف",()->showQueueHistory(slot))',ui)

    def test_history_is_scoped_to_the_selected_account(self):
        ui=(JAVA/'MultiAccountActivity.java').read_text(encoding='utf-8')
        block=ui[ui.index('void showQueueHistory(int slot)'):ui.index('void pauseSlot(int slot)')]
        self.assertIn('JobStore.load(this,slot)',block)
        self.assertIn('Vault.load(this,slot)',block)
        self.assertIn('history.page(owner,0,20)',block)
        self.assertIn('history.total(owner)',block)

    def test_uncertain_review_requires_queue_stopped_and_user_choice(self):
        ui=(JAVA/'MultiAccountActivity.java').read_text(encoding='utf-8')
        block=ui[ui.index('void reviewNextUncertain(int slot)'):ui.index('void pauseSlot(int slot)')]
        self.assertIn('AccountSlots.running(slot)',block)
        self.assertIn('JobStore.needsReview(row)',block)
        self.assertIn('پیام را در روبیکا دیدم',block)
        self.assertIn('ارسال تأیید نشد؛ عبور',block)

    def test_review_persists_manual_result_without_dispatch(self):
        ui=(JAVA/'MultiAccountActivity.java').read_text(encoding='utf-8')
        block=ui[ui.index('void resolveUncertain(int slot,int index,String expectedPhone,String expectedGuid,long expectedRnd,boolean seen)'):ui.index('void pauseSlot(int slot)')]
        self.assertIn('expectedPhone.equals(row.optString("phone"))',block)
        self.assertIn('expectedGuid.equals(row.optString("guid"))',block)
        self.assertIn('expectedRnd!=row.optLong("rnd")',block)
        self.assertIn('JobStore.review(job,index,seen,System.currentTimeMillis())',block)
        self.assertIn('JobStore.save(this,slot,job)',block)
        self.assertIn('history.archive(job,row)',block)
        self.assertNotIn('.send(',block)
        self.assertNotIn('startForegroundService',block)


if __name__=='__main__':
    unittest.main(verbosity=2)
