"""Standalone desktop workspace. Does not read or write old launcher registrations."""
import argparse, json, os, sys, subprocess, webbrowser, traceback
from pathlib import Path
from live import Manager, APPS, app_info
from m2_links import attach_link, set_link, get_link, preferred_app, valid_report
from m2_layout import dashboard_rows, report_rows
from catalog import discover, safe, LABELS, snapshot, save_diagnostics, browser_portal
HERE=Path(__file__).resolve().parent
OUT=HERE/'output'

def open_resource(root,rel,folder=False):
    p=root/rel
    if not safe(p,root,folder):raise FileNotFoundError(f'File no longer available: {rel}. Click Refresh.')
    if os.name=='nt':os.startfile(str(p))
    elif p.suffix.lower() in ('.html','.htm'):webbrowser.open(p.as_uri())
    else:subprocess.Popen(['xdg-open',str(p)])

def load_rows(root):
    rows=attach_link(discover(root),OUT)
    row=rows[1]
    row['live_dashboards']=[x['target'] for x in dashboard_rows(root,row) if x['kind']=='live']
    row['display_powerbi_count']=len(report_rows(root,row))
    if row['live_dashboards']:row['status']='Live dashboard available'
    elif not row['resources']['dashboard'] and row['status']=='Live dashboard detected':row['status']='Live app environment missing'
    return rows

def gui(root, smoke=False):
    import tkinter as tk
    from tkinter import ttk, messagebox, filedialog
    class App:
        def __init__(self):
            self.w=tk.Tk();self.w.title('FIN360 AI | Launcher v5.0.2');self.w.geometry('1250x780');self.w.minsize(1000,580)
            if (HERE/'FIN360_AI.ico').is_file():
                try:self.w.iconbitmap(str(HERE/'FIN360_AI.ico'))
                except tk.TclError:pass
            self.pending_browser=set();self.manager=Manager(root,OUT/'logs'); self.w.protocol('WM_DELETE_WINDOW',self.close);self.rows=[]; self.selected=0;self.dark=True;self.query=tk.StringVar();self.query.trace_add('write',lambda *_:self.nav_render());self.note=tk.StringVar(value='Ready');self.load();self.build();self.w.after(700,self.poll_live)
        def load(self):
            self.rows=load_rows(root);save_diagnostics(root,self.rows,OUT);browser_portal(root,self.rows,OUT)
        def palette(self):
            return ('#0e1928','#18283b','#23374d','#eff5ff','#aabed1','#147d7a','#ffffff') if self.dark else ('#edf2f8','#ffffff','#e0e8f0','#16283b','#466077','#08746e','#ffffff')
        def build(self):
            for c in self.w.winfo_children():c.destroy()
            self.bg,self.panel,self.muted,self.fg,self.sub,self.accent,self.white=self.palette();self.w.configure(bg=self.bg)
            self.w.grid_columnconfigure(1,weight=1);self.w.grid_rowconfigure(1,weight=1)
            head=tk.Frame(self.w,bg=self.bg,padx=22,pady=12);head.grid(row=0,column=0,columnspan=2,sticky='ew');head.columnconfigure(0,weight=1)
            self.label(head,'FIN360 AI  /  WORKSPACE',22,True).grid(row=0,column=0,sticky='w');self.label(head,'Financial intelligence terminal  •  local research  •  v5.0.2',10,color=self.sub).grid(row=1,column=0,sticky='w')
            self.button(head,'Refresh files',self.refresh).grid(row=0,column=1,padx=5);self.button(head,'Light / dark',self.toggle).grid(row=0,column=2,padx=5)
            self.side=tk.Frame(self.w,bg=self.panel,padx=12,pady=12,width=284);self.side.grid(row=1,column=0,sticky='nsw',padx=(16,8),pady=6);self.side.grid_propagate(False);self.side.grid_columnconfigure(0,weight=1);self.side.grid_rowconfigure(3,weight=1)
            self.label(self.side,'WORKSPACES',11,True,color=self.sub,bg=self.panel).grid(row=0,column=0,sticky='w',pady=(0,8));e=tk.Entry(self.side,textvariable=self.query,bg=self.muted,fg=self.fg,insertbackground=self.fg,relief='flat',font=('Segoe UI',11));e.grid(row=1,column=0,sticky='ew',ipady=7,pady=(0,7));self.label(self.side,'Search by module or topic',9,color=self.sub,bg=self.panel).grid(row=2,column=0,sticky='w')
            navbox=tk.Frame(self.side,bg=self.panel);navbox.grid(row=3,column=0,sticky='nsew');self.navcanvas=tk.Canvas(navbox,bg=self.panel,highlightthickness=0);ns=ttk.Scrollbar(navbox,orient='vertical',command=self.navcanvas.yview);self.navcanvas.configure(yscrollcommand=ns.set);ns.pack(side='right',fill='y');self.navcanvas.pack(side='left',fill='both',expand=True);self.nav=tk.Frame(self.navcanvas,bg=self.panel);nw=self.navcanvas.create_window((0,0),window=self.nav,anchor='nw');self.nav.bind('<Configure>',lambda e:self.navcanvas.configure(scrollregion=self.navcanvas.bbox('all')));self.navcanvas.bind('<Configure>',lambda e:self.navcanvas.itemconfigure(nw,width=e.width));self.bind_wheel(self.navcanvas)
            self.button(self.side,'Live apps / server controls',self.live_panel).grid(row=4,column=0,sticky='ew',pady=(8,4));self.button(self.side,'GitHub portfolio folder',self.portfolio).grid(row=5,column=0,sticky='ew',pady=(0,4));self.button(self.side,'Diagnostics & help',self.diagnostics).grid(row=6,column=0,sticky='ew')
            main=tk.Frame(self.w,bg=self.bg);main.grid(row=1,column=1,sticky='nsew',padx=(8,16),pady=6);self.canvas=tk.Canvas(main,bg=self.bg,highlightthickness=0);s=ttk.Scrollbar(main,orient='vertical',command=self.canvas.yview);self.canvas.configure(yscrollcommand=s.set);s.pack(side='right',fill='y');self.canvas.pack(side='left',fill='both',expand=True);self.content=tk.Frame(self.canvas,bg=self.bg);win=self.canvas.create_window((0,0),window=self.content,anchor='nw');self.content.bind('<Configure>',lambda e:self.canvas.configure(scrollregion=self.canvas.bbox('all')));self.canvas.bind('<Configure>',lambda e:self.canvas.itemconfigure(win,width=e.width));self.bind_wheel(self.canvas)
            tk.Label(self.w,textvariable=self.note,bg=self.bg,fg=self.sub,anchor='w',padx=18,pady=7,font=('Segoe UI',10)).grid(row=2,column=0,columnspan=2,sticky='ew');self.nav_render();self.render();self.w.bind_all('<MouseWheel>',self.global_wheel);self.w.bind_all('<Button-4>',self.global_wheel);self.w.bind_all('<Button-5>',self.global_wheel)
        def global_wheel(self,e):
            widget=self.w.winfo_containing(e.x_root,e.y_root)
            if widget is None:return
            for c in (self.navcanvas,self.canvas):
                if str(widget).startswith(str(c)):
                    c.yview_scroll(-1 if getattr(e,'num',0)==4 or getattr(e,'delta',0)>0 else 1,'units');return 'break'
        def bind_wheel(self,c):
            def wheel(e):c.yview_scroll(-1 if getattr(e,'num',0)==4 or getattr(e,'delta',0)>0 else 1,'units');return 'break'
            c.bind('<MouseWheel>',wheel);c.bind('<Button-4>',wheel);c.bind('<Button-5>',wheel)
        def label(self,p,t,size=11,bold=False,color=None,bg=None,**kw):return tk.Label(p,text=t,font=('Segoe UI',size,'bold' if bold else 'normal'),bg=bg or self.bg,fg=color or self.fg,anchor='w',justify='left',**kw)
        def button(self,p,t,cmd,primary=False):return tk.Button(p,text=t,command=cmd,bg=self.accent if primary else self.muted,fg=self.white if primary else self.fg,activebackground=self.accent,activeforeground=self.white,relief='flat',cursor='hand2',font=('Segoe UI',10,'bold' if primary else 'normal'),padx=11,pady=8,wraplength=250)
        def nav_render(self):
            if not hasattr(self,'nav') or not self.nav.winfo_exists():return
            for c in self.nav.winfo_children():c.destroy()
            self.button(self.nav,'Overview',lambda:self.select(0),self.selected==0).pack(fill='x',pady=(7,5))
            q=self.query.get().strip().lower()
            for r in self.rows:
                i=r['id'];title=f'{i:02}  {r["title"]}'+('  · planned' if r["status"].startswith("Planned") else "")
                if q and q not in (title+' '+r['description']+' module '+str(i)).lower():continue
                self.button(self.nav,title,lambda i=i:self.select(i),self.selected==i).pack(fill='x',pady=3)
        def select(self,i):self.selected=i;self.nav_render();self.render()
        def toggle(self):self.dark=not self.dark;self.build()
        def refresh(self):
            try:self.load();self.nav_render();self.render();self.note.set('File inventory refreshed successfully.')
            except Exception as e:messagebox.showerror('Refresh failed',str(e));self.note.set('Refresh failed. Existing files unchanged.')
        def portfolio(self):
            if safe(root/'GitHub_Portfolio',root,True):self.launch('GitHub_Portfolio',True)
            else:messagebox.showinfo('GitHub portfolio','The local GitHub_Portfolio folder was not detected. No repository was created or changed.')
        def close(self):
            if any(self.manager.running(k) for k in APPS) and not messagebox.askyesno('Close FIN360','Stop the live apps started by this launcher and exit?'):return
            try:self.manager.close()
            except Exception as e:messagebox.showerror('Stop failed',str(e));return
            self.w.destroy()
        def poll_live(self):
            for key, var in getattr(self,'live_vars',{}).items():
                state=self.manager.state(key);var.set(state)
            for key in list(self.pending_browser):
                state=self.manager.state(key)
                if state=='Ready':
                    self.pending_browser.discard(key);self.open_live(key);self.note.set('Server ready; browser opened. Check dashboard for app-level errors.')
                elif state.startswith(('Exited','Not ready','Stopped')):
                    self.pending_browser.discard(key);self.note.set(f'{key}: {state}. See live app log.')
            self.w.after(900,self.poll_live)
        def start_live(self,key):
            try:
                self.manager.start(key);self.pending_browser.add(key);self.note.set('Starting live app. Browser opens automatically when the server is ready.')
            except Exception as e:messagebox.showerror('Unable to start',str(e))
        def open_live(self,key):
            if self.manager.state(key)=='Ready':webbrowser.open(f'http://127.0.0.1:{APPS[key][3]}')
            else:messagebox.showinfo('Live app','Start this app and wait for Ready. Check its log if it exits.')
        def stop_live(self,key):
            try:self.pending_browser.discard(key);self.manager.stop(key);self.note.set('Managed app stopped.')
            except Exception as e:messagebox.showerror('Unable to stop',str(e))
        def dashboard_m2(self):
            for key in ('credit_research','credit_baseline'):
                if self.manager.running(key):
                    self.start_live(key);return
            key=preferred_app(root,app_info)
            if key:self.start_live(key)
            else:messagebox.showinfo('Module 2','No working local app path detected. Check the app and Python environment in Live app controls.')
        def locate_m2_report(self):
            path=filedialog.askopenfilename(title='Locate your Module 2 Power BI report',initialdir=str(root),filetypes=[('Power BI report or project','*.pbix *.pbip')])
            if not path:return
            try:
                set_link(OUT,Path(path));self.refresh();self.note.set('Module 2 Power BI report linked. Original file unchanged.')
            except Exception as e:messagebox.showerror('Unable to link report',str(e))
        def open_m2_report(self):
            p=get_link(OUT)
            if p and valid_report(p):
                try:
                    if os.name=='nt':os.startfile(str(p))
                    else:subprocess.Popen(['xdg-open',str(p)])
                    self.note.set('Open requested: '+p.name)
                except Exception as e:messagebox.showerror('Unable to open report',str(e))
                return
            files=self.rows[1]['resources']['powerbi']
            if files:self.launch(files[0]);return
            self.locate_m2_report()
        def live_panel(self):
            self.clear();self.label(self.content,'Live app controls',24,True).pack(anchor='w');self.live_cards()
        def live_cards(self, module=None):
            self.live_vars={}
            for key,(i,folder,script,port) in APPS.items():
                if module and module!=i:continue
                f=self.card(); title={'valuation':'Module 1 • Valuation','credit_baseline':'Module 2 • Baseline credit','credit_research':'Module 2 • Research / UCI'}[key]
                self.label(f,title,13,True,bg=self.panel).pack(anchor='w');ready=app_info(root,key)[4]
                self.label(f,f'{script}  |  localhost:{port}  |  '+('App and Python detected' if ready else 'App or environment missing'),10,color=self.sub,bg=self.panel,wraplength=510).pack(anchor='w')
                v=tk.StringVar(value=self.manager.state(key));self.live_vars[key]=v;tk.Label(f,textvariable=v,bg=self.panel,fg=self.fg).pack(anchor='w')
                bar=tk.Frame(f,bg=self.panel);bar.pack(fill='x',pady=5)
                start=self.button(bar,'Start',lambda k=key:self.start_live(k),True);start.pack(side='left',padx=3)
                if not ready:start.configure(state='disabled')
                self.button(bar,'Open browser',lambda k=key:self.open_live(k)).pack(side='left',padx=3);self.button(bar,'Stop',lambda k=key:self.stop_live(k)).pack(side='left',padx=3);self.button(bar,'Log',lambda k=key:self.open_diagnostic('output/logs/'+k+'.log')).pack(side='left',padx=3)

        def launch(self,rel,folder=False):
            try:open_resource(root,rel,folder);self.note.set('Open requested: '+Path(rel).name)
            except Exception as e:messagebox.showerror('Unable to open resource',str(e));self.note.set('Open failed. Try Refresh files.')
        def clear(self):
            self.live_vars={}
            for c in self.content.winfo_children():c.destroy()
            self.canvas.yview_moveto(0)
        def card(self):
            f=tk.Frame(self.content,bg=self.panel,padx=14,pady=12);f.pack(fill='x',pady=5);return f
        def render(self):
            self.clear()
            if not self.selected:
                snap=snapshot(root,self.rows);self.label(self.content,'Overview',25,True).pack(anchor='w',pady=(0,4));self.label(self.content,'Installed workspaces below. Find planned modules using the sidebar.',11,color=self.sub).pack(anchor='w',pady=(0,12))
                k=self.card();k.grid_columnconfigure((0,1,2),weight=1)
                for j,(n,v) in enumerate([('Installed projects',f'{snap["installed_modules"]}/40'),('Dashboards found',f'{snap["dashboard_modules"]}/40'),('Power BI resources',str(sum(r.get('display_powerbi_count',len(r['resources']['powerbi'])) for r in self.rows))) ]):
                    self.label(k,n,10,color=self.sub,bg=self.panel).grid(row=0,column=j,sticky='w',padx=8);self.label(k,v,24,True,bg=self.panel).grid(row=1,column=j,sticky='w',padx=8)
                for r in self.rows:
                    if not r['installed'] and r['status'].startswith('Planned'):continue
                    f=self.card();f.columnconfigure(0,weight=1);self.label(f,f'M{r["id"]:02}  {r["title"]}',12,True,bg=self.panel,wraplength=430).grid(row=0,column=0,sticky='w');self.label(f,r['status']+'  |  '+r['description'],10,color=self.sub,bg=self.panel,wraplength=430).grid(row=1,column=0,sticky='w');self.button(f,'Open workspace',lambda i=r['id']:self.select(i),True).grid(row=0,column=1,rowspan=2,padx=5)
            else:
                r=self.rows[self.selected-1];self.label(self.content,f'MODULE {r["id"]:02}  /  {r["status"]}',11,True,color=self.sub).pack(anchor='w');self.label(self.content,r['title'],22,True,wraplength=610).pack(anchor='w',pady=6);self.label(self.content,r['description'],11,color=self.sub,wraplength=610).pack(anchor='w')
                f=self.card();self.label(f,'Quick access',14,True,bg=self.panel).pack(anchor='w');bar=tk.Frame(f,bg=self.panel);bar.pack(fill='x',pady=8)
                for j,(k,t) in enumerate([('dashboard','Dashboard'),('excel','Excel'),('powerbi','Power BI'),('guide','Guide'),('folder','Folder')]):
                    v=r['resources'][k];cmd=lambda v=v,k=k:self.launch(v[0],k=='folder');enabled=bool(v)
                    if r['id']==2 and k=='dashboard':
                        cmd=self.dashboard_m2 if preferred_app(root,app_info) else cmd;enabled=bool(dashboard_rows(root,r))
                    if r['id']==2 and k=='powerbi':
                        cmd=self.open_m2_report;enabled=True
                        if not v and not r.get('linked_powerbi'):t='Locate Power BI'
                    b=self.button(bar,t,cmd,k=='dashboard');b.grid(row=j//3,column=j%3,padx=3,pady=3,sticky='ew');bar.columnconfigure(j%3,weight=1)
                    if not enabled:b.configure(state='disabled',cursor='arrow')
                if r['id']!=2 and not r['resources']['dashboard']:self.label(f,'No dashboard HTML detected. Other available files remain accessible.',10,color=self.sub,bg=self.panel,wraplength=520).pack(anchor='w')
                if r['id']==1:self.live_cards(1)
                for k,v in r['resources'].items():
                    if k=='data':continue
                    if r['id']==2 and k in ('dashboard','powerbi'):
                        items=dashboard_rows(root,r) if k=='dashboard' else report_rows(root,r)
                        f=self.card();self.label(f,f'{LABELS[k]}  ({len(items)})',13,True,bg=self.panel).pack(anchor='w')
                        if not items:
                            self.label(f,'App or environment not detected' if k=='dashboard' else 'Use Locate Power BI to link your saved report.',10,color=self.sub,bg=self.panel).pack(anchor='w')
                        for item in items:
                            rr=tk.Frame(f,bg=self.panel);rr.pack(fill='x',pady=4);rr.columnconfigure(0,weight=1)
                            self.label(rr,item['name'],10,True,bg=self.panel,wraplength=440).grid(row=0,column=0,sticky='w')
                            self.label(rr,item['detail'],9,color=self.sub,bg=self.panel,wraplength=440).grid(row=1,column=0,sticky='w')
                            if item['kind']=='live':cmd=lambda key=item['target']:self.start_live(key)
                            elif item['kind']=='linked':cmd=self.open_m2_report
                            else:cmd=lambda rel=item['target']:self.launch(rel)
                            self.button(rr,'Open',cmd).grid(row=0,column=1,rowspan=2)
                        continue
                    f=self.card();self.label(f,f'{LABELS[k]}  ({len(v)})',13,True,bg=self.panel).pack(anchor='w')
                    if not v:
                        self.label(f,'Not detected',10,color=self.sub,bg=self.panel).pack(anchor='w');continue
                    for rel in v:
                        rr=tk.Frame(f,bg=self.panel);rr.pack(fill='x',pady=4);rr.columnconfigure(0,weight=1);self.label(rr,Path(rel).name,10,True,bg=self.panel,wraplength=440).grid(row=0,column=0,sticky='w');self.label(rr,rel,9,color=self.sub,bg=self.panel,wraplength=440).grid(row=1,column=0,sticky='w');self.button(rr,'Open',lambda rel=rel,k=k:self.launch(rel,k=='folder')).grid(row=0,column=1,rowspan=2)
                if r['id']==2:
                    f=self.card();self.label(f,'Module 2 settings',13,True,bg=self.panel).pack(anchor='w');self.button(f,'Link / change Power BI report',self.locate_m2_report).pack(anchor='w',pady=5);self.button(f,'Live apps / server controls',self.live_panel).pack(anchor='w',pady=5);self.label(f,'Use server controls to stop one credit app before switching to the other.',10,color=self.sub,bg=self.panel,wraplength=620).pack(anchor='w')
                f=self.card();self.label(f,f'Data exports ({len(r["resources"]["data"])})',13,True,bg=self.panel).pack(anchor='w');self.label(f,'Open the project folder to inspect CSV and SQLite outputs.',10,bg=self.panel,color=self.sub,wraplength=520).pack(anchor='w');
                for rel in sorted(set(str(Path(x).parent) for x in r['resources']['data'])):self.button(f,rel,lambda rel=rel:self.launch(rel,True)).pack(anchor='w',pady=3)
        def open_diagnostic(self,rel,folder=False):
            try:open_resource(HERE,rel,folder)
            except Exception as e:messagebox.showerror('Unable to open diagnostic',str(e))
        def diagnostics(self):
            self.clear();self.label(self.content,'Diagnostics & help',24,True).pack(anchor='w');f=self.card();self.label(f,'This launcher uses actual files, not modules.local.json. Missing files are not regenerated. No financial models, old launcher settings or Git repositories are modified.',12,bg=self.panel,wraplength=570).pack(anchor='w');self.label(f,'Root: '+str(root),10,bg=self.panel,color=self.sub,wraplength=550).pack(anchor='w',pady=8);self.button(f,'Open diagnostic folder',lambda:self.open_diagnostic('output',True),True).pack(anchor='w');self.button(f,'Open browser fallback',lambda:self.open_diagnostic('output/workspace_portal.html')).pack(anchor='w',pady=6);self.button(f,'Back to overview',lambda:self.select(0)).pack(anchor='w')
    a=App()
    if smoke:
        a.w.update()
        for i in (2,3):
            a.select(i);a.w.update_idletasks()
            headings=[c.winfo_children()[0].cget('text') for c in a.content.winfo_children() if isinstance(c,tk.Frame) and c.winfo_children() and isinstance(c.winfo_children()[0],tk.Label)]
            assert headings[0]=='Quick access' and headings[1].startswith('Dashboards  (') and headings[2].startswith('Excel models  (') and headings[3].startswith('Power BI reports  ('),headings
        [a.select(i) for i in range(1,41)];a.toggle();a.refresh();a.live_panel();a.diagnostics();a.w.update();a.w.destroy();print('GUI smoke test passed');return
    a.w.mainloop()

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,default=HERE.parent);ap.add_argument('--audit',action='store_true');ap.add_argument('--browser',action='store_true');ap.add_argument('--smoke',action='store_true');a=ap.parse_args();root=a.root.resolve();rows=load_rows(root);save_diagnostics(root,rows,OUT);portal=browser_portal(root,rows,OUT)
    if a.audit:print(json.dumps(snapshot(root,rows),indent=2));return
    if a.browser:webbrowser.open(portal.as_uri());return
    try:gui(root,a.smoke)
    except Exception:
        (OUT/'launcher_error.log').write_text(traceback.format_exc(),encoding='utf-8');print('Desktop interface failed. See output/launcher_error.log.');
        if a.smoke:raise
        webbrowser.open(portal.as_uri())
if __name__=='__main__':main()
