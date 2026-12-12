"""Local build driver. No shell execution, no implicit Git mutations."""
import argparse, datetime, enum, hashlib, json, os, pathlib, re, shlex, shutil, subprocess, sys, tempfile
ROOT=pathlib.Path(__file__).resolve().parents[2]
os.chdir(ROOT)
class Error(enum.IntEnum):
    OK=0; ARGUMENTS=1; CONFIG=2; DEPENDENCY=3; BUILD=4; LINK=5; RUN=6; TEST=7; GIT=8; IO=9; STATE=10; REPORT=11; INTERNAL=12
class Failure(Exception):
    def __init__(self,code,message): self.code=code; super().__init__(message)
class Session:
    def __init__(self):
        base=ROOT/'build/logs'; base.mkdir(parents=True,exist_ok=True)
        self.path=pathlib.Path(tempfile.mkdtemp(prefix=datetime.datetime.now().strftime('%Y%m%d-%H%M%S-'),dir=base)); self.events=[]
    def run(self,args,code=Error.BUILD,timeout=180):
        name=f'{len(self.events)+1:02d}-{pathlib.Path(args[0]).stem}.log'; path=self.path/name
        try:
            p=subprocess.run([str(x) for x in args],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=timeout)
            data=p.stdout; rc=p.returncode
        except subprocess.TimeoutExpired as e: data=(e.stdout or b'')+b'\nTIMEOUT'; rc=None
        except OSError as e: data=str(e).encode(); rc=None
        path.write_bytes(data); text=data.decode('utf-8',errors='replace')
        self.events.append(dict(command=list(map(str,args)),native=rc,log=name))
        if rc!=0:
            print('\n'.join(text.splitlines()[-8:])); raise Failure(code,f'{name}: native={rc}')
        return text.strip()
    def finish(self,code,message):
        (self.path/'session.json').write_text(json.dumps(dict(code=int(code),message=message,events=self.events),indent=2),encoding='utf-8')
        print(f'[{"OK" if not code else "FAIL"}] {message} | PGR-{int(code):02d}')
        print('Logs:',self.path.relative_to(ROOT))
        try: report(self.path)
        except ModuleNotFoundError as e:
            print('[WARN] PDF unavailable:',e)
            print('[INFO] Install: python -m pip install -r build/tools/requirements.txt')
        except Exception as e: print('[WARN] PDF unavailable:',e)
def tool(name):
    p=shutil.which(name)
    if not p: raise Failure(Error.DEPENDENCY,f'{name} not found in PATH')
    return p
def config():
    parts=[]
    for n in ('MAJOR','MINOR','PATCH','RC'):
        p=ROOT/f'build/version/{n}.txt'; v=p.read_text().strip()
        if not re.fullmatch(r'[0-9]{1,9}',v): raise Failure(Error.CONFIG,f'Invalid {p.name}')
        parts.append(v)
    flags={}
    for n in ('STANDARD','DEBUGGING','OPTIMIZATION','OTHER','WARNINGS','LINKING'):
        flags[n]=shlex.split((ROOT/f'build/compiler/FLAG_{n}.txt').read_text(),posix=True)
    return '.'.join(parts[:3])+'-RC.'+parts[3],flags
def doctor(s,target):
    cc=tool('g++'); version=s.run([cc,'-dumpfullversion'],Error.DEPENDENCY); machine=s.run([cc,'-dumpmachine'],Error.DEPENDENCY)
    print(f'[ENV] GCC {version} | {machine} | {target}')
    inc=[]; libs=['-luser32','-lgdi32']; gtk_version=None
    if target=='gtk':
        pc=tool('pkg-config'); gtk_version=s.run([pc,'--modversion','gtk4'],Error.DEPENDENCY); inc=shlex.split(s.run([pc,'--cflags','gtk4'],Error.DEPENDENCY)); libs=shlex.split(s.run([pc,'--libs','gtk4'],Error.DEPENDENCY))
        print('[ENV] GTK',gtk_version)
    else:
        if 'mingw' not in machine.lower(): raise Failure(Error.DEPENDENCY,'WinAPI requires MinGW target')
    (s.path/f'tools-{target}.json').write_text(json.dumps(dict(compiler=cc,version=version,machine=machine,gtk=gtk_version,includes=inc,libraries=libs),indent=2))
    return cc,inc,libs
def compiler_path(path):
    # Keep project paths relative: MinGW child tools may lose Unicode
    # characters when forwarding absolute Windows paths.
    return str(path.relative_to(ROOT))

def build(s,target):
    version,flags=config(); cc,inc,libs=doctor(s,target)
    src=[ROOT/'main.cpp',ROOT/f'gui/{target}/app.cpp',*sorted((ROOT/'core').rglob('*.cpp'))]
    out=ROOT/f'bin/{target}/main.exe'; out.parent.mkdir(parents=True,exist_ok=True)
    obj=ROOT/f'build/obj/{target}'; obj.mkdir(parents=True,exist_ok=True)
    work=pathlib.Path(tempfile.mkdtemp(prefix='attempt-',dir=obj)); objects=[]
    common=sum((flags[k] for k in ('STANDARD','DEBUGGING','OPTIMIZATION','OTHER','WARNINGS')),[])
    print(f'[BUILD] {version} | {len(src)} translation units')
    for i,p in enumerate(src):
        o=work/f'{i}.o'; s.run([cc,'-DUSE_'+target.upper(),*common,*inc,'-c',compiler_path(p),'-o',compiler_path(o)]); objects.append(compiler_path(o))
    candidate=work/'main.exe'; s.run([cc,*objects,*libs,*flags['LINKING'],'-o',compiler_path(candidate)],Error.LINK)
    if not candidate.is_file() or not candidate.stat().st_size: raise Failure(Error.STATE,'Missing candidate')
    digest=hashlib.sha256(candidate.read_bytes()).hexdigest()
    os.replace(candidate,out)
    state=ROOT/f'build/state/{target}.json'; state.parent.mkdir(parents=True,exist_ok=True)
    tmp=state.with_suffix('.tmp'); tmp.write_text(json.dumps(dict(version=version,artifact=str(out.relative_to(ROOT)),sha256=digest,build='SUCCESS',run='NOT_RUN',test='NOT_RUN',session=str(s.path.relative_to(ROOT))),indent=2)); os.replace(tmp,state)
    print('[ARTIFACT]',out.relative_to(ROOT))
    if (ROOT/'build/TOOLS.txt').exists(): print('[INFO] Declared tool versions: build/TOOLS.txt (not enforced)')
def run(s,target):
    p=ROOT/f'bin/{target}/main.exe'
    if not p.is_file(): raise Failure(Error.STATE,'Build first')
    state=ROOT/f'build/state/{target}.json'
    data=json.loads(state.read_text()) if state.exists() else {}
    if data.get('sha256')!=hashlib.sha256(p.read_bytes()).hexdigest(): raise Failure(Error.STATE,'Artifact does not match recorded build')
    print('[RUN] Close window to finish')
    try:
        s.run([str(p)],Error.RUN,timeout=None); data['run']='SUCCESS'
    except Failure:
        data['run']='FAIL'; raise
    finally:
        tmp=state.with_suffix('.tmp'); tmp.write_text(json.dumps(data,indent=2)); os.replace(tmp,state)
def repo(s,n,quiet,todo):
    git=tool('git'); p=ROOT/todo
    if p.is_file():
        tasks=re.findall(r'^\s*[-*+]\s+\[([ xX])\]',p.read_text(encoding='utf-8-sig'),re.M); print(f'[TODO] {sum(x.lower()=="x" for x in tasks)}/{len(tasks)} done')
    else: print('[WARN] TODO missing')
    status=s.run([git,'status','--short','--branch'],Error.GIT); print('\n'.join(status.splitlines()[:21]))
    if not quiet:
        try: print(s.run([git,'log','--graph','--oneline','--decorate','-n',str(n)],Error.GIT))
        except Failure: print('[WARN] History unavailable')
def report(path):
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Preformatted
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.pagesizes import A4
    from xml.sax.saxutils import escape
    import textwrap
    styles=getSampleStyleSheet(); story=[]
    def heading(t): story.append(Paragraph(escape(t),styles['Heading2']))
    def lines(t):
        # ASCII escape preserves non-ASCII log bytes as readable escape sequences with built-in fonts.
        t=t.encode('ascii','backslashreplace').decode(); chunks=[]
        for line in t.splitlines(): chunks.extend(textwrap.wrap(line,95,replace_whitespace=False,drop_whitespace=False) or [''])
        for i in range(0,len(chunks),35): story.append(Preformatted('\n'.join(chunks[i:i+35]),styles['Code']))
    story.append(Paragraph('PGR / Build diagnostic report',styles['Title'])); data=json.loads((path/'session.json').read_text()); heading('Session result'); lines(json.dumps(data,indent=2))
    heading('Compiler diagnostics (heuristic)'); found=[]
    for p in sorted(path.glob('*.log')):
        for line in p.read_bytes().decode('utf-8','replace').splitlines():
            if re.search(r'\b(?:fatal error|error|warning):|undefined reference|TIMEOUT',line,re.I): found.append(f'{p.name}: {line}')
    lines('\n'.join(found) or 'No matching diagnostic lines; not proof of success.')
    heading('Project structure (source and configuration)'); lines('\n'.join(str(p.relative_to(ROOT)) for p in sorted(ROOT.rglob('*')) if p.is_file() and not any(x in p.relative_to(ROOT).parts for x in ('.git','logs','obj','bin','__pycache__'))))
    for p in sorted(path.glob('*.log')): heading(p.name); lines(p.read_bytes().decode('utf-8','replace'))
    for p in sorted(path.glob('tools-*.json')): heading(p.name); lines(p.read_text())
    SimpleDocTemplate(str(path/'report.pdf'),pagesize=A4).build(story); print('PDF:',(path/'report.pdf').relative_to(ROOT))
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('command',nargs='?',default='winapi',choices=['winapi','gtk','build','run','doctor','test','repo','report','status','help']); ap.add_argument('target',nargs='?',default='winapi',choices=['winapi','gtk','all']); ap.add_argument('-n',type=int,default=10); ap.add_argument('-q',action='store_true'); ap.add_argument('-t',default='TODO.md'); 
    try: a=ap.parse_args()
    except SystemExit as e: return 0 if e.code==0 else 1
    if a.command=='help': ap.print_help(); return 0
    if a.n<1 or a.n>1000: print('[FAIL] -n must be 1..1000'); return 1
    s=Session(); code=Error.OK; message='Completed'
    try:
        targets=['winapi','gtk'] if a.target=='all' else [a.target]
        if a.command in ('winapi','gtk'): build(s,a.command); run(s,a.command)
        elif a.command=='build':
            for t in targets: build(s,t)
        elif a.command=='doctor':
            for t in targets: doctor(s,t)
        elif a.command=='run':
            for t in targets: run(s,t)
        elif a.command=='test':
            cc=tool('g++'); exe=s.path/'error_test.exe'; s.run([cc,'-std=c++17','-Wall','-Wextra','-Werror','tests/error_test.cpp','-o',compiler_path(exe)],Error.TEST); s.run([str(exe)],Error.TEST)
        elif a.command=='repo': repo(s,a.n,a.q,a.t)
        elif a.command=='status':
            for t in targets:
                p=ROOT/f'build/state/{t}.json'; print(t, p.read_text() if p.exists() else 'UNKNOWN')
        elif a.command=='report':
            for p in sorted((ROOT/'build/logs').glob('*/session.json')):
                try: report(p.parent)
                except Exception as e: raise Failure(Error.REPORT,str(e))
    except Failure as e: code=e.code; message=str(e)
    except (OSError,ValueError) as e: code=Error.IO if isinstance(e,OSError) else Error.CONFIG; message=str(e)
    except Exception as e: code=Error.INTERNAL; message=str(e)
    s.finish(code,message); return int(code)
if __name__=='__main__': sys.exit(main())
