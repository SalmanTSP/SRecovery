import unittest, tempfile, zipfile, plistlib, hashlib
from pathlib import Path
from dataclasses import replace
from unittest.mock import patch
import core as c

class TestCore(unittest.TestCase):
    def setUp(self):
        self.text=(c.BASE/'tests'/'sample_log.txt').read_text();self.e=c.analyse(self.text);self.d=c.Device(0x123456,'iPhone12,1','n104ap','iPhone 11');self.f=c.Firmware('27.2.1','24B156','Customer Upgrade Install (IPSW)',5892)
    def test_formula(self):self.assertEqual(c.calculate(self.e,self.d,self.f),6733)
    def test_3u_only(self):self.assertEqual(c.analyse('Product Build: 24B156\nfailed to install splat\nERROR: Unable to restore iDevice(-100).').kind,'suspected')
    def test_plain_error(self):self.assertNotEqual(c.analyse('error -100').kind,'confirmed')
    def test_wrong_device(self):
        with self.assertRaises(ValueError):c.calculate(self.e,replace(self.d,ecid=5),self.f)
    def test_wrong_build(self):
        with self.assertRaises(ValueError):c.calculate(self.e,self.d,replace(self.f,build='24B157'))
    def test_wrong_size(self):
        with self.assertRaises(ValueError):c.calculate(self.e,self.d,replace(self.f,real=5000))
    def test_missing_ecid(self):
        with self.assertRaises(ValueError):c.calculate(replace(self.e,ecids=()),self.d,self.f)
    def test_erase_block(self):
        with self.assertRaises(ValueError):c.calculate(c.analyse(self.text+'\nrequested restore behavior: Erase'),self.d,self.f)
    def test_success_block(self):self.assertEqual(c.analyse(self.text+'\nStatus: Restore Finished\n').kind,'success')
    def test_stale_session(self):self.assertNotEqual(c.analyse('restore library built X\n'+self.text+'\nrestore library built Y\nother error').kind,'confirmed')
    def test_dfu(self):
        with self.assertRaises(ValueError):c.parse_device('MODE: DFU\nECID: 0x123456\nPRODUCT: iPhone12,1\nMODEL: n104ap')
    def test_recovery(self):self.assertEqual(c.parse_device('MODE: Recovery\nECID: 0x123456\nPRODUCT: iPhone12,1\nMODEL: n104ap\nNAME: iPhone 11'),self.d)
    def test_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.ipsw';m={'SupportedProductTypes':['iPhone12,1'],'ProductVersion':'27.2.1','ProductBuildVersion':'24B156','BuildIdentities':[{'Info':{'DeviceClass':'n104ap','RestoreBehavior':'Update','Variant':self.f.variant,'Cryptex1,SystemOSSize':5892}}]}
            with zipfile.ZipFile(p,'w') as z:z.writestr('BuildManifest.plist',plistlib.dumps(m))
            self.assertEqual(c.firmware(p,self.d),self.f)
            with self.assertRaises(ValueError):c.firmware(p,replace(self.d,product='iPhone99,1'))
            c.verify_local_ipsw(p,{'filesize':p.stat().st_size,'sha256sum':hashlib.sha256(p.read_bytes()).hexdigest()})
            with self.assertRaises(ValueError):c.verify_local_ipsw(p,{'filesize':p.stat().st_size,'sha256sum':'0'*64})
    def test_safe_flags(self):
        p=c.Plan(self.d,self.f,6733,Path('test.ipsw'),Path('test.log'),Path('engine'),'hash',(1,2),'hash');a=c.restore_args(p,Path('restore.log'))
        self.assertIn(self.f.variant,a);self.assertIn(hex(self.d.ecid),a)
        for flag in ['-e','--erase','-y','--no-input','--ignore-errors','--latest','--custom']:self.assertNotIn(flag,a)
    def test_unsigned(self):
        class R:
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def read(self,*args):return b'{"firmwares":[{"buildid":"24B156","signed":false}]}'
        with patch('urllib.request.urlopen',return_value=R()):
            with self.assertRaises(ValueError):c.sign_info('iPhone12,1','24B156')
    def test_excess(self):
        with self.assertRaises(ValueError):c.calculate(replace(self.e,free=20000),self.d,self.f)
if __name__=='__main__':unittest.main(verbosity=2)
