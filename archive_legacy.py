"""Explicit, reversible retirement of old launcher folders. No module files touched."""
from pathlib import Path
import argparse, json, shutil, datetime
from catalog import safe
from live import occupied
NAMES=('FIN360_Launcher','FIN360_Launcher_V4','FIN360_Launcher_Repair','FIN360_Modern_Launcher_Upgrade','FIN360_Launcher_Backups')
def retire(root):
    root=root.resolve();base=root/'Archived_Launcher_Files';base.mkdir(exist_ok=True)
    if not safe(base,root,True):raise ValueError('Archive directory is not safe')
    dest=base/('retired_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f'));dest.mkdir()
    moves=[]
    try:
        for name in NAMES:
            p=root/name
            if not p.exists():continue
            if not safe(p,root,True):raise ValueError('Unsafe legacy directory: '+name)
            p.rename(dest/name);moves.append(name)
        (dest/'RESTORE.json').write_text(json.dumps({'folders':moves},indent=2),encoding='utf-8')
    except Exception:
        for name in reversed(moves):(dest/name).rename(root/name)
        raise
    return dest

def restore(root,dest):
    root=root.resolve();dest=dest.resolve()
    if not safe(dest,root/'Archived_Launcher_Files',True):raise ValueError('Choose a retirement folder under Archived_Launcher_Files')
    manifest=dest/'RESTORE.json'
    if not safe(manifest,dest):raise ValueError('Missing restore manifest')
    names=json.loads(manifest.read_text(encoding='utf-8'))['folders']
    if not isinstance(names,list) or len(names)!=len(set(names)) or any(n not in NAMES for n in names):raise ValueError('Unexpected restore manifest')
    for n in names:
        if (root/n).exists() or not safe(dest/n,dest,True):raise ValueError('Cannot restore without overwriting or missing folder: '+n)
    moved=[]
    try:
        for n in names:(dest/n).rename(root/n);moved.append(n)
    except Exception:
        for n in reversed(moved):(root/n).rename(dest/n)
        raise

def main():
    p=argparse.ArgumentParser();p.add_argument('--restore',type=Path);a=p.parse_args();root=Path(__file__).resolve().parent.parent
    if any(occupied(port) for port in (8501,8511,8512,8513)):raise SystemExit('Close all FIN360 live apps first. No files moved.')
    if a.restore:restore(root,a.restore);print('Legacy folders restored.');return
    print('Close ALL launchers before proceeding. This moves only the known old launcher folders. Old desktop shortcuts should be removed separately.')
    if input('Type ARCHIVE to confirm: ').strip()!='ARCHIVE':print('Cancelled.');return
    print('Archive:',retire(root))
if __name__=='__main__':main()
