"""Module 2 display resources, separate from filesystem inventory."""
from pathlib import Path
from live import app_info
from m2_links import valid_report


def dashboard_rows(root, row, info=app_info):
    result=[]
    for key,label in [('credit_research','Research / UCI dashboard'),('credit_baseline','Baseline credit dashboard')]:
        folder,script,_,port,ready=info(root,key)
        if ready:
            result.append({'kind':'live','target':key,'name':label,
                           'detail':str(script.relative_to(root))+'  |  Local Streamlit'})
    for rel in row['resources']['dashboard']:
        result.append({'kind':'file','target':rel,'name':Path(rel).name,'detail':rel})
    return result


def report_rows(root,row):
    result=[];seen=set()
    linked=row.get('linked_powerbi')
    if linked and valid_report(Path(linked)):
        p=Path(linked)
        result.append({'kind':'linked','target':str(p),'name':p.name,'detail':str(p)+'  |  Linked report'})
        seen.add(p.resolve())
    for rel in row['resources']['powerbi']:
        p=root/rel
        if p.resolve() not in seen:
            result.append({'kind':'file','target':rel,'name':p.name,'detail':rel})
            seen.add(p.resolve())
    return result
