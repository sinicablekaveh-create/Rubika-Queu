from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]
JAVA=ROOT/'app/src/main/java/ir/sinicable/rubikaqueue'
class LoginSendV3(unittest.TestCase):
    def test_three_accounts_have_separate_login_and_vault_paths(self):
        ui=(JAVA/'MultiAccountActivity.java').read_text()
        vault=(JAVA/'Vault.java').read_text()
        self.assertIn('for(int slot=1;slot<=3;slot++)buildPanel(slot)',ui)
        self.assertIn('Vault.save(this,slot,a.client.session())',ui)
        self.assertIn('Vault.load(this,slot)',ui)
        self.assertIn('vault_"+slot',vault)
    def test_login_is_saved_before_optional_server_verification(self):
        ui=(JAVA/'MultiAccountActivity.java').read_text()
        block=ui[ui.index('void signIn(int slot)'):ui.index('void testAccount(int slot)')]
        self.assertLess(block.index('a.client.signIn(otp,a.codeHash)'),block.index('Vault.save(this,slot,a.client.session())'))
        self.assertIn('a.client.verifySession()',block)
        self.assertIn('a.verified=false',block)
    def test_explicit_self_test_only_targets_the_same_account(self):
        ui=(JAVA/'MultiAccountActivity.java').read_text()
        block=ui[ui.index('void testAccount(int slot)'):ui.index('void logout(int slot)')]
        self.assertIn('live.verifySession()',block)
        self.assertIn('live.send(live.guid,',block)
        self.assertNotIn('a.imported',block)
    def test_each_queue_verifies_account_before_recipient_processing(self):
        for suffix in ('','2','3'):
            src=(JAVA/f'QueueService{suffix}.java').read_text()
            self.assertIn('client.verifySession();',src)
            self.assertLess(src.index('client.verifySession();'),src.index('processPending(job,client);'))
    def test_send_does_not_retry_by_endpoint_failover(self):
        src=(JAVA/'RubikaClient.java').read_text()
        self.assertIn('safeFailoverMethod(method)',src)
        self.assertIn('"getUserInfo".equals(method)',src)
        self.assertNotIn('"sendMessage".equals(method)',src[src.index('private boolean safeFailoverMethod'):src.index('private boolean hostSpecificFailure')])
if __name__=='__main__': unittest.main(verbosity=2)
