import json, os, tempfile, time, unittest, zipfile, plistlib, hashlib
from pathlib import Path
from unittest.mock import patch, Mock
from dataclasses import replace
import core as c
import extensions as x
from app import Studio, AGREEMENT_VERSION
from selftest import run_selftest, SYNTHETIC

class ReleaseChecks(unittest.TestCase):
    def test_exact_boosty_destination(self):
        s=Studio();self.assertTrue(s.international_donation()['available'])
        with patch('app.webbrowser.open',return_value=True) as w:
            self.assertTrue(s.open_international_donation()['ok']);w.assert_called_once_with('https://boosty.to/srecovery/donate')
    def test_boosty_browser_failure(self):
        with patch('app.webbrowser.open',return_value=False):self.assertFalse(Studio().open_international_donation()['ok'])
    def test_invalid_donation_configs(self):
        with tempfile.TemporaryDirectory() as t,patch.object(c,'BASE',Path(t)),patch('app.webbrowser.open') as w:
            p=Path(t)/'donation.json'
            for content in ('null','{','{"international_url":5}','{"international_url":"https://boosty.to/other/donate"}','{"international_url":"http://boosty.to/srecovery/donate"}','{"international_url":"https://boosty.to@evil.test/srecovery/donate"}'):
                p.write_text(content);self.assertFalse(Studio().international_donation()['available']);self.assertFalse(Studio().open_international_donation()['ok'])
            w.assert_not_called()
    def test_missing_window_blocks_restore(self):
        s=Studio();s._plan=Mock();self.assertFalse(s.restore(True,AGREEMENT_VERSION)['ok'])
    def test_packaged_resource_check(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'report.json';self.assertEqual(run_selftest(p),0);d=json.loads(p.read_text());self.assertEqual(d['checks']['cryptex_mib'],6733);self.assertTrue(d['ok'])
    def test_log_discovery(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);(root/'iPhoneUpdater.log').write_text(SYNTHETIC);(root/'Firmware').mkdir();(root/'Firmware'/'unrelated.log').write_text('x')
            with patch.object(c,'candidate_roots',return_value=[root]):self.assertEqual(c.discover_logs(),[root/'iPhoneUpdater.log'])
    def test_end_to_end_preflight_with_mock_device(self):
        d=c.Device(0x123456,'iPhone12,1','n104ap','iPhone 11')
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);log=root/'update.log';log.write_text(SYNTHETIC);fw=root/'fw.ipsw';exe=root/'engine.exe';exe.write_bytes(b'engine')
            m={'SupportedProductTypes':[d.product],'ProductVersion':'27.2.1','ProductBuildVersion':'24B156','BuildIdentities':[{'Info':{'DeviceClass':d.board,'RestoreBehavior':'Update','Variant':'Customer Upgrade Install (IPSW)','Cryptex1,SystemOSSize':5892}}]}
            with zipfile.ZipFile(fw,'w') as z:z.writestr('BuildManifest.plist',plistlib.dumps(m))
            row={'filesize':fw.stat().st_size,'sha256sum':hashlib.sha256(fw.read_bytes()).hexdigest()}
            with patch.object(c,'check_engine'),patch.object(c,'get_device',return_value=d),patch.object(c,'sign_info',return_value=row),patch.object(c,'engine_bin',return_value=exe),patch.object(c,'command',return_value=(0,'Found device in Recovery mode\niPhone12,1')) as cmd,patch.object(c,'DATA',root):
                plan=c.make_plan(root,fw,log);self.assertEqual(plan.value,6733);self.assertIn('--no-action',cmd.call_args.args[0]);c.revalidate(plan)
                log.write_text(SYNTHETIC+'\nchanged');self.assertRaises(ValueError,c.revalidate,plan)
    def test_restore_result_does_not_claim_user_data(self):
        s=Studio()
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'restore.log';p.write_text('Done sending Cryptex1,SystemOS\nStatus: Restore Finished\n');proc=Mock();proc.poll.return_value=0;proc.returncode=0
            s._run_restore(Mock(),lambda plan:(proc,p));self.assertIn('проверьте загрузку и данные',s.state()['result']);self.assertEqual(s.state()['progress'],100)
            proc.returncode=1;s._run_restore(Mock(),lambda plan:(proc,p));self.assertIn('не подтверждён',s.state()['result']);self.assertIsNone(s.state()['progress'])
    def test_normal_info_fields(self):
        def output(root,name,args=(),timeout=30):
            if name=='idevice_id':return 'a'*40
            return {'ProductType':'iPhone12,1','ProductVersion':'27.2.1','BatteryCurrentCapacity':'81','TotalDataAvailable':'1000','TotalDiskCapacity':'2000'}.get(args[-1],'Unavailable')
        with patch.object(x,'run',side_effect=output):
            result=x.normal_info('engine');self.assertEqual(result['ProductType'],'iPhone12,1');self.assertEqual(result['BatteryCurrentCapacity'],81)
    def test_mode_commands_target_single_device(self):
        with patch.object(x,'normal_id',return_value='a'*40),patch.object(x,'run',return_value='OK') as r:
            x.change_mode('engine','enter_recovery');self.assertEqual(r.call_args.args[1:3],('ideviceenterrecovery',['a'*40]))
            x.change_mode('engine','restart');self.assertEqual(r.call_args.args[1:3],('idevicediagnostics',['-u','a'*40,'restart']))
    def test_backup_manifest_verification(self):
        with tempfile.TemporaryDirectory() as t,patch.object(x,'normal_id',return_value='a'*40),patch.object(x,'run',return_value='true'),patch.object(x,'tool',return_value=Path('idevicebackup2.exe')):
            dest=Path(t)/'backup'
            def fake(*args,**kwargs):
                p=dest/'phone';p.mkdir();(p/'Manifest.plist').write_bytes(plistlib.dumps({'IsEncrypted':True}));proc=Mock();proc.wait.return_value=0;return proc
            with patch.object(x.subprocess,'Popen',side_effect=fake) as start:
                self.assertTrue(x.encrypted_backup('engine',dest)['encrypted']);self.assertIn('--full',start.call_args.args[0])
    def test_catalog_and_updates_mock(self):
        class R:
            def __init__(self,v):self.v=v
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def read(self,*args):return json.dumps(self.v).encode()
        with patch('urllib.request.urlopen',return_value=R({'firmwares':[{'version':'27.2.1','buildid':'24B156','signed':True}]})):
            self.assertTrue(x.catalog('iPhone12,1')[0]['signed'])
        with patch('urllib.request.urlopen',return_value=R({'tag_name':'v9.0.0'})):
            self.assertTrue(x.release_check('owner/repo')['newer'])
    def test_firmware_inventory(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'fw.ipsw'
            with zipfile.ZipFile(p,'w') as z:z.writestr('BuildManifest.plist',plistlib.dumps({'ProductVersion':'27.2.1','ProductBuildVersion':'24B156','SupportedProductTypes':['iPhone12,1']}))
            with patch.object(c,'discover_ipsw',return_value=[p]):self.assertEqual(x.firmware_inventory()[0]['build'],'24B156')
    def test_backend_ui_versions(self):
        for name in ('ui.html','BUILD_EXE.cmd','BUILD_SETUP.cmd','SRecovery.iss','version_info.txt'):
            self.assertIn(c.VERSION,(c.BASE/name).read_text(encoding='utf-8'),name)
    def test_cryptex_launch_environment_and_command_mock(self):
        from types import SimpleNamespace
        d=c.Device(0x123456,'iPhone12,1','n104ap','iPhone 11');f=c.Firmware('27.2.1','24B156','Customer Upgrade Install (IPSW)',5892)
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);p=c.Plan(d,f,6733,root/'fw.ipsw',root/'log',root/'engine','hash',(1,2),'hash')
            with patch.object(c,'DATA',root),patch.object(c,'os',SimpleNamespace(name='nt')),patch.object(c,'revalidate') as rv,patch.object(c,'env_for',return_value={'PATH':'test'}),patch.object(c.subprocess,'Popen',return_value=Mock()) as proc:
                c.launch_restore(p);rv.assert_called_once_with(p);args=proc.call_args.args[0];env=proc.call_args.kwargs['env']
                self.assertEqual(env[c.MARKER.decode()],'6733');self.assertIn(hex(d.ecid),args);self.assertIn(f.variant,args);self.assertNotIn('--erase',args);self.assertNotIn('--no-input',args)
    def test_standard_launch_no_override_mock(self):
        from types import SimpleNamespace
        d=c.Device(0x123456,'iPhone12,1','n104ap','iPhone 11');f=c.Firmware('27.2.1','24B156','Customer Upgrade Install (IPSW)',5892)
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);log=root/'log';log.write_text('unknown error');p=c.Plan(d,f,0,root/'fw.ipsw',log,root/'engine','hash',(1,2),'hash')
            with patch.object(c,'DATA',root),patch.object(x,'os',SimpleNamespace(name='nt')),patch.object(c,'revalidate'),patch.object(c,'env_for',return_value={'PATH':'test'}),patch.object(x.subprocess,'Popen',return_value=Mock()) as proc:
                x.launch_standard(p);self.assertNotIn(c.MARKER.decode(),proc.call_args.kwargs['env']);self.assertNotIn('--erase',proc.call_args.args[0])
