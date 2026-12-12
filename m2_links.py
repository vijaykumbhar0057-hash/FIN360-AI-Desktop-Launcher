"""Explicit user-selected native Power BI file, not a financial-data copy."""
import json, os
from pathlib import Path

def valid_report(p):
    try:
        p=Path(p)
        return p.is_absolute() and p.suffix.lower() in ('.pbix','.pbip') and p.is_file() and not p.is_symlink()
    except (TypeError,ValueError,OSError):return False

def get_link(out):
    try:
        p=Path(json.loads((out/'module2_powerbi.local.json').read_text(encoding='utf-8'))['path'])
        return p if valid_report(p) else None
    except (OSError,ValueError,TypeError,KeyError):return None

def set_link(out,p):
    p=Path(p)
    if not valid_report(p):raise ValueError('Choose an existing .pbix or .pbip file.')
    out.mkdir(parents=True,exist_ok=True)
    f=out/'module2_powerbi.local.json';tmp=f.with_suffix('.tmp')
    tmp.write_text(json.dumps({'path':str(p)},indent=2),encoding='utf-8');os.replace(tmp,f)
    return p

def attach_link(rows,out):
    p=get_link(out)
    rows[1]['linked_powerbi']=str(p) if p else None
    return rows

def preferred_app(root,info):
    for key in ('credit_research','credit_baseline'):
        if info(root,key)[4]:return key
    return None
