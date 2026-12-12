import tempfile, unittest, json
from pathlib import Path
from catalog import discover, save_diagnostics, browser_portal, safe
from launcher import open_resource
class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
    def make(self,p,text='fixture'):
        f=self.root/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(text);return f
    def seed(self):
        self.make('FIN360_AI_Stage12/docs/offline_dashboard.html');self.make('FIN360_AI_Stage12/data/source/FIN360_AI_Stage_11_Research_Master.xlsx')
        for i in range(2,10):
            self.make(f'FIN360_Module{i}_Final/output/dashboard.html');self.make(f'FIN360_Module{i}_Final/FIN360_Module{i}_Final_Master.xlsx');self.make(f'FIN360_PowerBI_Module{i}/report.pbip')
        self.make('FIN360_M10_Final_Deployment/output/overview.html');self.make('FIN360_M10_Final_Deployment/output/terminal.html')
    def test_all_ten(self):
        self.seed();rows=discover(self.root);self.assertEqual(len(rows),40);self.assertTrue(all(r['installed'] and r['resources']['dashboard'] for r in rows[:10]));self.assertTrue(all(not r['installed'] for r in rows[10:]))
    def test_empty(self):
        self.assertTrue(all(r['status'] in ('Not found','Planned / not installed') for r in discover(self.root)))
    def test_module1_special(self):
        self.seed();r=discover(self.root)[0];self.assertEqual(len(r['resources']['excel']),1)
    def test_ignores_old_stage(self):
        self.make('FIN360_Module3_Stage3/output/dashboard.html');self.assertFalse(discover(self.root)[2]['installed'])
    def test_no_template(self):
        self.make('FIN360_Module9_Final/terminal_template.html');self.assertFalse(discover(self.root)[8]['resources']['dashboard'])
    def test_nested_report(self):
        self.make('FIN360_PowerBI_Module7/a/b/report.pbix');self.assertEqual(len(discover(self.root)[6]['resources']['powerbi']),1)
    def test_pbix_priority(self):
        self.seed();self.make('FIN360_Module4_Treasury.pbix');r=discover(self.root)[3];self.assertTrue(r['resources']['powerbi'][0].endswith('.pbix'))
    def test_no_cross_module(self):
        self.make('FIN360_Module10_Master.pbix');rows=discover(self.root);self.assertFalse(rows[0]['resources']['powerbi']);self.assertEqual(len(rows[9]['resources']['powerbi']),1)
    def test_m10_priority(self):
        self.seed();self.make('FIN360_Module10_Final/output/dashboard.html');self.assertIn('Final_Deployment',discover(self.root)[9]['resources']['dashboard'][0])
    def test_resources_only(self):
        self.make('FIN360_Module5_Final/output/summary.csv');self.assertEqual(discover(self.root)[4]['status'],'Resources found')
    def test_ignore_legacy(self):
        self.make('FIN360_Module3_Final/legacy/stage3/output/dashboard.html');self.assertFalse(discover(self.root)[2]['resources']['dashboard'])
    def test_ignore_lockfile(self):
        self.make('FIN360_Module8_Final/~$Master.xlsx');self.assertFalse(discover(self.root)[7]['resources']['excel'])
    def test_old_config_untouched(self):
        p=self.make('FIN360_Launcher/modules.local.json','broken json');discover(self.root);self.assertEqual(p.read_text(),'broken json')
    def test_diagnostic(self):
        self.seed();p=save_diagnostics(self.root,discover(self.root),self.root/'diagnostic');self.assertEqual(json.loads(p.read_text())['dashboard_modules'],10)
    def test_browser_escaping(self):
        self.make('FIN360_Module4_Final/output/dashboard & x.html');p=browser_portal(self.root,discover(self.root),self.root/'diagnostic');self.assertIn('dashboard &amp; x.html',p.read_text())
    def test_missing_open(self):
        self.assertRaises(FileNotFoundError,open_resource,self.root,'missing.html')
    def test_escape_open(self):
        self.assertRaises(FileNotFoundError,open_resource,self.root,'../outside.html')
    def test_removed_after_scan(self):
        p=self.make('FIN360_Module9_Final/output/dashboard.html');discover(self.root);p.unlink();self.assertFalse(safe(p,self.root))
    def test_symlink_escape(self):
        with tempfile.TemporaryDirectory() as outside:
            p=Path(outside)/'dashboard.html';p.touch();q=self.root/'FIN360_Module4_Final/output/dashboard.html';q.parent.mkdir(parents=True)
            try:q.symlink_to(p)
            except OSError:self.skipTest('symlinks unavailable')
            self.assertFalse(discover(self.root)[3]['resources']['dashboard'])
if __name__=='__main__':unittest.main()
