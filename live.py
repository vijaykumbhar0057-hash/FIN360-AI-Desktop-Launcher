"""Local-only server manager; never kills processes it did not launch."""
from pathlib import Path
import os, sys, socket, subprocess, urllib.request, time
from catalog import safe

APPS={'valuation':(1,'FIN360_AI_Stage12','app.py',8511),'credit_baseline':(2,'FIN360_Module2_Final','streamlit_app.py',8512),'credit_research':(2,'FIN360_Module2_Final','streamlit_app_uci.py',8512)}

def python_for(folder):
    p=folder/('.venv/Scripts/python.exe' if os.name=='nt' else '.venv/bin/python')
    return p if p.is_file() else None

def app_info(root,key):
    i,dirname,script,port=APPS[key];folder=root/dirname;app=folder/script;py=python_for(folder)
    return folder,app,py,port, bool(safe(app,root) and py and safe(py,root))

def occupied(port):
    with socket.socket() as s:
        s.settimeout(.2);return s.connect_ex(('127.0.0.1',port))==0

def healthy(port):
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(f'http://127.0.0.1:{port}/_stcore/health',timeout=.25) as response:
            return response.status==200 and response.read(32).strip().lower()==b'ok'
    except (OSError,ValueError):return False

class Manager:
    def __init__(self,root,out):self.root=root;self.out=out;self.jobs={}
    def running(self,key):return key in self.jobs and self.jobs[key][0].poll() is None
    def start(self,key):
        if key not in APPS:raise ValueError('Unknown application')
        if self.running(key):return APPS[key][3]
        folder,app,py,port,ready=app_info(self.root,key)
        if not ready:raise RuntimeError('App or its existing .venv Python is missing. Run the original module setup; no packages were installed.')
        if APPS[key][0]==2 and any(self.running(k) for k in APPS if k!=key and APPS[k][0]==2):raise RuntimeError('Stop the other Module 2 variant first.')
        # Common legacy ports: do not start a second instance of the shared credit workflow.
        if occupied(port) or (APPS[key][0]==2 and any(occupied(p) for p in (8501,8513))):raise RuntimeError('A local port is occupied. Close any old or manually launched FIN360/Streamlit server first. No external process was stopped.')
        self.out.mkdir(parents=True,exist_ok=True);log=self.out/(key+'.log')
        env=os.environ.copy();env.pop('FIN360_OUTPUT',None)
        with log.open('w',encoding='utf-8') as f:
            proc=subprocess.Popen([str(py),'-m','streamlit','run',str(app),'--server.address','127.0.0.1','--server.port',str(port),'--server.headless','true','--browser.gatherUsageStats','false'],cwd=folder,env=env,stdout=f,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        self.jobs[key]=(proc,time.monotonic());return port
    def state(self,key):
        if key not in self.jobs:return 'Stopped'
        proc,started=self.jobs[key]
        if proc.poll() is not None:return f'Exited ({proc.returncode}); see log'
        if healthy(APPS[key][3]):return 'Ready'
        return 'Starting' if time.monotonic()-started<45 else 'Not ready; see log'
    def stop(self,key):
        if self.running(key):
            proc=self.jobs[key][0];proc.terminate()
            try:proc.wait(timeout=3)
            except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=3)
        self.jobs.pop(key,None)
    def close(self):
        for key in list(self.jobs):self.stop(key)
