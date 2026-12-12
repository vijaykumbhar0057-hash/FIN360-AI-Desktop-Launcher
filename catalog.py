"""Read-only discovery of known FIN360 project roots; no registration dependency."""
from pathlib import Path
import os, json, html, re
from datetime import datetime
TITLES = ['Financial Modelling & Valuation','Credit Risk & Digital Lending','Asset Management & Portfolio Risk','Treasury, Forex & ALM','Financial Planning & Analysis','Investment Banking & Transaction Advisory','Wealth Management & Financial Planning','Accounting, Audit & Fraud Analytics','Insurance & Actuarial Analytics','Integrated Financial Intelligence Terminal']
DESC = ['DCF · WACC · SOTP · transaction scenarios','Credit scoring · PD · lending workflow','Portfolio optimization · CAPM · VaR','FX hedging · bonds · liquidity · ALM','Budgets · forecasts · variance analysis','M&A · IPO · LBO · quality of earnings','Goals · SIP · retirement · asset allocation','Financial close · controls · anomaly screening','Pricing · reserving · solvency · reinsurance','Cross-module KPIs · research · scenarios']
TITLES += ['Banking & Basel Capital','Enterprise Risk & Stress Testing','AML, KYC & Financial Crime','Corporate Lending & Trade Finance','Project Finance & Infrastructure','Structured Finance & Securitization','Distressed Debt & Restructuring','Fixed Income & Yield Curves','Quantitative Derivatives & Market Risk','Banking Operations & Payments','Equity Research & Screening','Quantitative Finance & Factor Investing','Algorithmic Trading & Backtesting','Alternative Investments & Hedge Funds','Private Equity & Venture Capital','Real Estate Finance & REITs','Mutual Funds & Attribution','Pensions & Institutional Investment','ESG & Sustainable Finance','Macroeconomic Intelligence','Strategy & Business Consulting','Supply Chain Finance','Commercial Finance & Pricing','Corporate Tax & Transfer Pricing','SAP FICO & Process Automation','Financial Data Engineering','Predictive Financial Analytics','Generative AI Research & RAG','Agentic AI Finance','Enterprise Terminal Integration']
DESC += ['Capital adequacy · bank ratios','Risk frameworks · scenarios','Transaction monitoring · compliance','Syndication · trade instruments','Cash flows · DSCR','Credit structures · tranches','Recovery · turnaround','Duration · curve construction','Pricing · volatility · hedges','Payments · operational risk','Company screening · research','Factors · quantitative models','Rules · out-of-sample tests','AIF · alternative strategies','Fund economics · investment cases','Property cash flows · REITs','Fund comparison · attribution','Long-term liabilities · allocation','Sustainability · disclosures','Macro data · forecasting','Strategy · consulting cases','Working capital · operations','Margins · pricing','Tax scenarios · transfer pricing','Financial processes · controls','ETL · data quality','ML · validation','Grounded research · retrieval','Controlled automation · workflows','Cross-module integration']
LABELS = {'dashboard':'Dashboards','excel':'Excel models','powerbi':'Power BI reports','guide':'Learning & documentation','data':'Data exports','folder':'Project folders'}
SKIP={'legacy','backup','backups','tests','__pycache__','node_modules','venv','.venv','source_bundle','screenshots','sql_reports','workflow','source','test','static','assets','github_portfolio'}

def contained(p, root):
    try: p.resolve().relative_to(root.resolve()); return True
    except (OSError, ValueError, RuntimeError): return False

def safe(p,root, directory=False):
    try: return contained(p,root) and not p.is_symlink() and not getattr(p,'is_junction',lambda:False)() and (p.is_dir() if directory else p.is_file())
    except OSError: return False

def walk(base,root,depth=3):
    if not safe(base,root,True): return
    for here, dirs, files in os.walk(base,followlinks=False):
        p=Path(here); level=len(p.relative_to(base).parts)
        dirs[:]=sorted(d for d in dirs if level<depth and not d.startswith('.') and d.lower() not in SKIP and not any(x in d.lower() for x in ('backup','publication_kit','.report','.semanticmodel')) and safe(p/d,root,True))
        for f in sorted(files):
            q=p/f
            if not f.startswith(('~$','.')) and safe(q,root): yield q

def roots_for(root,i):
    if i==1: names=['FIN360_AI_Stage12']
    elif i==10: names=['FIN360_M10_Final_Deployment','FIN360_M10_Analytics_Upgrade','FIN360_Module10_Final']
    else: names=[f'FIN360_Module{i}_Final',f'FIN360_Module{i:02}_Final'] if i<10 else [f'FIN360_Module{i}_Final']
    return [root/n for n in names]

def classify(p):
    n=p.name.lower(); s=p.suffix.lower()
    if s in ('.html','.htm') and any(x in n for x in ('dashboard','terminal','overview','offline')) and 'template' not in n: return 'dashboard'
    if s in ('.xlsx','.xlsm','.xlsb') and ('master' in n or 'workbook' in n): return 'excel'
    if s in ('.pbix','.pbip'): return 'powerbi'
    if s in ('.md','.txt','.pdf') and any(x in n for x in ('readme','learning','guide','install','interview','research_report','data_dictionary','import')): return 'guide'
    if s in ('.csv','.sqlite','.db') and 'output' in [x.lower() for x in p.parts]: return 'data'
    return None

def discover(root):
    root=Path(root).resolve(); rows=[]
    for i in range(1,41):
        groups={k:[] for k in LABELS}; dirs=roots_for(root,i)
        bases=[*dirs,root/f'FIN360_PowerBI_Module{i}',root/f'FIN360_PowerBI_Module{i:02}']
        # Report-only directories whose names identify Module 2 explicitly.
        if i==2:
            for b in sorted(root.iterdir()) if root.is_dir() else []:
                n=b.name.lower()
                if safe(b,root,True) and n.startswith('fin360') and not any(x in n for x in ('backup','archive','stage','publication','github','source_bundle','kit','.report','.semanticmodel')) and ('powerbi' in n or 'power_bi' in n or 'power bi' in n or 'report' in n) and (re.search(r'(?:module|(?:^|[_-])m)[ _-]*0?2(?![0-9])',n) or (not re.search(r'(?:module|(?:^|[_-])m)[ _-]*[0-9]+',n) and re.search(r'credit[ _-]*risk|digital[ _-]*lending',n))):
                    bases.append(b)
        bases=list(dict.fromkeys(bases))
        for b in bases:
            if safe(b,root,True):
                groups['folder'].append(b)
                for p in walk(b,root):
                    k=classify(p)
                    if k and (i!=2 or b in dirs or k=='powerbi'): groups[k].append(p)
        # Module 1 keeps its corrected workbook under data/source, intentionally not recursively scanned.
        if i in (1,2):
            for p in sorted((dirs[0]/('data/source' if i==1 else 'source')).glob('*.xlsx')):
                if safe(p,root) and (classify(p)=='excel' or p.name.lower()=='stage10_master.xlsx'):groups['excel'].append(p)
        # Some exported PBIX/PBIP files were saved directly under FIN360_AI.
        for p in sorted(root.glob('*')):
            n=p.name.lower(); match=re.search(r'(?:module|(?:^|[_-])m)[ _-]*0?([0-9]+)(?![0-9])',n)
            named_credit=i==2 and not match and n.startswith('fin360') and re.search(r'credit[ _-]*risk|digital[ _-]*lending',n) and not any(x in n for x in ('backup','archive','stage','template'))
            if ((match and int(match.group(1))==i) or named_credit) and p.suffix.lower() in ('.pbix','.pbip') and safe(p,root):groups['powerbi'].append(p)
        def rank(p,k):
            n=p.name.lower(); base_index=next((j for j,b in enumerate(bases) if contained(p,b)),len(bases))
            if k=='powerbi':return (p.suffix.lower()!='.pbix',base_index,n)
            if k=='dashboard':return (base_index,0 if n in ('overview.html','dashboard.html','offline_dashboard.html') else 1,n)
            if k=='excel':return (base_index,'master' not in n,n)
            if k=='guide':return (base_index,0 if 'learning' in n else 1,n)
            return (base_index,n)
        for k,v in groups.items():groups[k]=sorted(set(v),key=lambda p:rank(p,k))
        installed=any(safe(b,root,True) for b in dirs)
        status='Dashboard ready' if groups['dashboard'] else ('Resources found' if any(groups[k] for k in ('excel','powerbi','guide','data')) else ('Folder only' if installed else ('Planned / not installed' if i>10 else 'Not found')))
        if i==2 and any(safe(b/script,root) for b in dirs for script in ('streamlit_app_uci.py','streamlit_app.py')) and not groups['dashboard']:
            status='Live dashboard detected'
        rows.append({'id':i,'title':TITLES[i-1],'description':DESC[i-1],'status':status,'installed':installed,'resources':{k:[str(p.relative_to(root)) for p in v] for k,v in groups.items()}})
    return rows

def snapshot(root, rows):
    return {'version':'5.0.2','checked_at':datetime.now().astimezone().isoformat(),'root':str(root),'installed_modules':sum(r['installed'] for r in rows),'dashboard_modules':sum(bool(r['resources']['dashboard'] or r.get('live_dashboards')) for r in rows),'modules':rows,'note':'File availability only; no financial validation or app launch test.'}

def save_diagnostics(root,rows,out):
    out.mkdir(parents=True,exist_ok=True); p=out/'launcher_status.json'; p.write_text(json.dumps(snapshot(root,rows),indent=2),encoding='utf-8');return p

def browser_portal(root,rows,out):
    out.mkdir(parents=True,exist_ok=True); sections=[]
    for r in rows:
        links=[]
        for k in LABELS:
            if k=='data': continue
            v=r['resources'][k]
            if v: links.append('<h3>'+LABELS[k]+'</h3>'+''.join(f'<a href="{html.escape((root/x).as_uri(),quote=True)}">{html.escape(Path(x).name)}</a> ' for x in v))
        sections.append(f'<section><small>MODULE {r["id"]:02} · {html.escape(r["status"])}</small><h2>{html.escape(r["title"])}</h2><p>{html.escape(r["description"])}</p>'+''.join(links)+'</section>')
    p=out/'workspace_portal.html';p.write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>FIN360 AI v5</title><style>body{background:#0e1928;color:#e5efff;font:16px system-ui;margin:36px}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:16px}section{background:#1b2b40;padding:20px;border-radius:12px}a{color:#8de8dc;display:block;margin:8px 0}small{color:#8de8dc}h3{font-size:14px}</style><h1>FIN360 AI | Workspace portal</h1><p>Read-only fallback. Desktop app required for native file launching; browsers may download files rather than open them. Generated snapshot; refresh via the launcher.</p><main>'+''.join(sections)+'</main></html>',encoding='utf-8');return p
