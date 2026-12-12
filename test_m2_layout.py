import tempfile,unittest
from pathlib import Path
from catalog import discover,snapshot
from m2_links import attach_link,set_link
from m2_layout import dashboard_rows,report_rows
class LayoutTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
    def make(self,rel):
        p=self.root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.touch();return p
    def row(self):return discover(self.root)[1]
    def info(self,root,key):
        script=root/'FIN360_Module2_Final'/('streamlit_app_uci.py' if key=='credit_research' else 'streamlit_app.py')
        return script.parent,script,None,8512,script.is_file()
    def test_live_preferred(self):
        self.make('FIN360_Module2_Final/streamlit_app.py');self.make('FIN360_Module2_Final/streamlit_app_uci.py')
        self.assertEqual([x['target'] for x in dashboard_rows(self.root,self.row(),self.info)],['credit_research','credit_baseline'])
    def test_no_live_fake(self):self.assertEqual(dashboard_rows(self.root,self.row(),self.info),[])
    def test_html_preserved(self):
        self.make('FIN360_Module2_Final/output/dashboard.html');self.assertEqual(dashboard_rows(self.root,self.row(),self.info)[0]['kind'],'file')
    def test_link_only(self):
        p=self.make('Other/my_report.pbix');out=self.root/'local';set_link(out,p);row=attach_link(discover(self.root),out)[1];self.assertEqual(report_rows(self.root,row)[0]['target'],str(p))
    def test_no_duplicate_link(self):
        p=self.make('FIN360_PowerBI_Module2/report.pbix');out=self.root/'local';set_link(out,p);row=attach_link(discover(self.root),out)[1];self.assertEqual(len(report_rows(self.root,row)),1)
    def test_link_priority(self):
        self.make('FIN360_PowerBI_Module2/a.pbix');p=self.make('Other/b.pbip');out=self.root/'local';set_link(out,p);row=attach_link(discover(self.root),out)[1];self.assertEqual([x['kind'] for x in report_rows(self.root,row)],['linked','file'])
    def test_missing_link(self):
        p=self.make('Other/my_report.pbix');row=self.row();row['linked_powerbi']=str(p);p.unlink();self.assertFalse(report_rows(self.root,row))
    def test_live_count(self):
        rows=discover(self.root);rows[1]['live_dashboards']=['credit_research'];self.assertEqual(snapshot(self.root,rows)['dashboard_modules'],1)
if __name__=='__main__':unittest.main()
