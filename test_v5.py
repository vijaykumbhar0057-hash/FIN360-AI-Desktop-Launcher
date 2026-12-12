import unittest,tempfile,socket
from pathlib import Path
from unittest.mock import patch,MagicMock
from catalog import discover
from live import Manager,app_info,occupied,APPS
class UpgradeTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name);self.m=Manager(self.root,self.root/'logs')
    def make(self,rel):
        p=self.root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.touch();return p
    def test_future(self):
        self.make('FIN360_Module11_Final/output/dashboard.html');r=discover(self.root)[10];self.assertTrue(r['installed']);self.assertEqual(r['status'],'Dashboard ready')
    def test_40(self):
        self.make('FIN360_Module40_Final/output/dashboard.html');self.assertTrue(discover(self.root)[39]['installed'])
    def test_future_old_stage(self):
        self.make('FIN360_Module11_Stage1/output/dashboard.html');self.assertFalse(discover(self.root)[10]['installed'])
    def test_missing_app(self):
        self.assertFalse(app_info(self.root,'valuation')[4]);self.assertRaises(RuntimeError,self.m.start,'valuation')
    def test_unknown_app(self):self.assertRaises(ValueError,self.m.start,'unknown')
    def test_port(self):
        with socket.socket() as s:
            s.bind(('127.0.0.1',0));s.listen();self.assertTrue(occupied(s.getsockname()[1]))
    @patch('live.subprocess.Popen')
    @patch('live.occupied',return_value=True)
    @patch('live.app_info')
    def test_occupied_refusal(self,info,occ,popen):
        info.return_value=(self.root,self.root/'app.py',self.root/'python',8511,True);self.assertRaises(RuntimeError,self.m.start,'valuation');popen.assert_not_called()
    @patch('live.app_info')
    def test_other_credit_variant(self,info):
        info.return_value=(self.root,self.root/'app.py',self.root/'python',8512,True);proc=MagicMock();proc.poll.return_value=None;self.m.jobs['credit_baseline']=(proc,0);self.assertRaises(RuntimeError,self.m.start,'credit_research')
    @patch('live.subprocess.Popen')
    @patch('live.occupied',return_value=False)
    @patch('live.app_info')
    def test_start_stop(self,info,occ,popen):
        info.return_value=(self.root,self.root/'app.py',self.root/'python',8511,True);proc=popen.return_value;proc.poll.return_value=None;self.assertEqual(self.m.start('valuation'),8511);args=popen.call_args.args[0];self.assertIn('127.0.0.1',args);self.assertEqual(self.m.start('valuation'),8511);self.assertEqual(popen.call_count,1);self.m.stop('valuation');proc.terminate.assert_called_once();self.assertFalse(self.m.running('valuation'))
    def test_no_external_stop(self):self.m.stop('valuation');self.assertEqual(self.m.jobs,{})

class MigrationTests(unittest.TestCase):
    def test_archive_restore(self):
        from archive_legacy import retire,restore
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/'FIN360_Launcher').mkdir();(root/'FIN360_Launcher'/'settings.json').write_text('original');(root/'FIN360_Launcher_V4').mkdir();(root/'FIN360_Module9_Final').mkdir();(root/'FIN360_Launcher_V5').mkdir()
            a=retire(root);self.assertFalse((root/'FIN360_Launcher').exists());self.assertTrue((root/'FIN360_Module9_Final').exists());self.assertTrue((root/'FIN360_Launcher_V5').exists());restore(root,a);self.assertEqual((root/'FIN360_Launcher'/'settings.json').read_text(),'original')
    def test_restore_no_overwrite(self):
        from archive_legacy import retire,restore
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/'FIN360_Launcher').mkdir();a=retire(root);(root/'FIN360_Launcher').mkdir();self.assertRaises(ValueError,restore,root,a);self.assertTrue((a/'FIN360_Launcher').exists())

if __name__=='__main__':unittest.main()
