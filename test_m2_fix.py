import unittest,tempfile
from pathlib import Path
from catalog import discover
from m2_links import get_link,set_link,attach_link,preferred_app
class Module2Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name);self.out=self.root/'local'
    def make(self,rel):
        p=self.root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.touch();return p
    def reports(self):return discover(self.root)[1]['resources']['powerbi']
    def test_credit_alias(self):
        self.make('FIN360_AI_Credit_Risk.pbix');self.assertEqual(len(self.reports()),1)
    def test_zero_padded(self):
        self.make('FIN360_PowerBI_Module02/Report.pbip');self.assertEqual(len(self.reports()),1)
    def test_alias_directory(self):
        self.make('FIN360_Credit_Risk_PowerBI/Research.pbix');self.assertEqual(len(self.reports()),1)
    def test_exclude_archives_and_other_module(self):
        self.make('FIN360_Credit_Risk_PowerBI_Backup/old.pbix');self.make('FIN360_Module3_Credit_Risk_Report/Other.pbix');self.assertFalse(self.reports())
    def test_live_status(self):
        self.make('FIN360_Module2_Final/streamlit_app_uci.py');self.assertEqual(discover(self.root)[1]['status'],'Live dashboard detected')
    def test_link_persistence_and_removal(self):
        p=self.make('different/location/report.pbix');set_link(self.out,p);self.assertEqual(get_link(self.out),p);self.assertEqual(attach_link(discover(self.root),self.out)[1]['linked_powerbi'],str(p));p.unlink();self.assertIsNone(get_link(self.out))
    def test_invalid_link(self):
        p=self.make('wrong.pdf');self.assertRaises(ValueError,set_link,self.out,p);self.assertIsNone(get_link(self.out))
    def test_corrupt_config(self):
        self.out.mkdir();(self.out/'module2_powerbi.local.json').write_text('bad');self.assertIsNone(get_link(self.out))
    def test_preferred(self):
        self.assertEqual(preferred_app(self.root,lambda r,k:(None,None,None,None,True)),'credit_research')
        self.assertEqual(preferred_app(self.root,lambda r,k:(None,None,None,None,k=='credit_baseline')),'credit_baseline')
        self.assertIsNone(preferred_app(self.root,lambda r,k:(None,None,None,None,False)))
if __name__=='__main__':unittest.main()
