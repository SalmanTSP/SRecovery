import unittest,json,tempfile
from pathlib import Path
from unittest.mock import patch
from app import Studio, LANGUAGES, TRANSLATIONS
import core as c
class TestLocalization(unittest.TestCase):
    def test_dictionary(self):
        self.assertTrue(all(set(x)=={'en','zh','ar'} for x in TRANSLATIONS.values()))
    def test_agreements(self):
        s=Studio()
        for lang,token in [('ru','необратимой потере'),('en','irreversible data loss'),('zh','不可逆'),('ar','لا رجعة فيه')]:
            self.assertIn(token,s.agreement(lang)['text'])
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(c,'DATA',Path(tmp)):
            s=Studio();self.assertTrue(s.set_language('ar')['ok']);self.assertEqual(Studio().state()['language'],'ar');self.assertFalse(s.set_language('../bad')['ok'])
    def test_empty_donation(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(c,'BASE',Path(tmp)):
            (Path(tmp)/'donation.json').write_text('{"phone":"","bank":""}')
            self.assertEqual(Studio().donation()['phone'],'');self.assertFalse(Studio().copy_donation()['ok'])
    def test_donation_validation(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(c,'BASE',Path(tmp)):
            p=Path(tmp)/'donation.json';p.write_text(json.dumps({'phone':'+12345678901','bank':'Test'}));self.assertEqual(Studio().donation()['bank'],'Test');p.write_text(json.dumps({'phone':'<script>','bank':'Test'}));self.assertEqual(Studio().donation()['phone'],'')

    def test_configured_donation(self):
        self.assertEqual(Studio().donation(), {'phone':'+79887869542','bank':'Сбербанк / Sberbank'})
