import unittest, time
from unittest.mock import patch, Mock
from pathlib import Path
from app import Studio, AGREEMENT_VERSION
import core as c

class TestStudio(unittest.TestCase):
    def setUp(self):self.s=Studio()
    def test_demo_removed(self):
        self.assertFalse(self.s.action('demo')['ok']); self.assertIsNone(self.s.state()['device']); self.assertFalse(self.s.state()['ready']); self.assertNotIn('demo',self.s.state())
    def test_no_plan(self):self.assertFalse(self.s.restore(True,AGREEMENT_VERSION)['ok'])
    def test_busy(self):
        self.s._busy=True;self.assertFalse(self.s.action('detect')['ok']);self.assertFalse(self.s._closing())
    def test_unknown_action(self):self.assertFalse(self.s.action('arbitrary shell')['ok'])
    def test_log_cursor(self):
        seq=self.s.state()['seq'];self.s._write('new');self.assertEqual(len(self.s.state(seq)['lines']),1)
    def test_detection_failure_blocks_restore(self):
        with patch.object(self.s,'_detect',side_effect=ValueError('no phone')):
            self.s.action('detect')
            for i in range(100):
                if not self.s.state()['busy']:break
                time.sleep(.01)
        self.assertIsNone(self.s.state()['device']);self.assertFalse(self.s.state()['ready'])
    def test_restore_requires_owner_confirmation(self):
        self.s._plan=Mock(); self.s._window=Mock();self.s._window.create_confirmation_dialog.return_value=False
        with patch.object(c,'launch_restore') as launch:
            self.assertFalse(self.s.restore(True,AGREEMENT_VERSION)['ok']);launch.assert_not_called()
    def test_consent_exact_bool(self):
        self.s._plan=Mock();self.assertFalse(self.s.restore('yes',AGREEMENT_VERSION)['ok'])
    def test_agreement_available(self):
        a=self.s.agreement();self.assertEqual(a['version'],AGREEMENT_VERSION);self.assertIn('необратимой потере',a['text'])
    def test_wrong_or_missing_version_blocks(self):
        self.s._plan=Mock()
        for args in [(True,), (True,'old'), (False,AGREEMENT_VERSION)]:
            self.assertFalse(self.s.restore(*args)['ok'])
    def test_acceptance_reaches_job(self):
        self.s._plan=Mock();self.s._window=Mock();self.s._window.create_confirmation_dialog.return_value=True
        with patch.object(self.s,'_job',return_value={'ok':True}) as job:
            self.assertTrue(self.s.restore(True,AGREEMENT_VERSION)['ok']);job.assert_called_once();self.assertIsNone(self.s._plan)
if __name__=='__main__':unittest.main()
