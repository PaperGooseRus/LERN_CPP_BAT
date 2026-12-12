"""Local build driver. No shell execution, no implicit Git mutations."""
import argparse, datetime, enum, hashlib, json, os, pathlib, re, shlex, shutil, subprocess, sys, tempfile
ROOT=pathlib.Path(__file__).resolve().parents[2]
os.chdir(ROOT)
import quality
class Error(enum.IntEnum):
    OK=0; ARGUMENTS=1; CONFIG=2; DEPENDENCY=3; BUILD=4; LINK=5; RUN=6; TEST=7; GIT=8; IO=9; STATE=10; REPORT=11; INTERNAL=12
class Failure(Exception):
    def __init__(self,code,message): self.code=code; super().__init__(message)
class Session:
    def __init__(self):
        base=ROOT/'build/logs'; base.mkdir(parents=True,exist_ok=True)
        self.path=pathlib.Path(tempfile.mkdtemp(prefix=datetime.datetime.now().strftime('%Y%m%d-%H%M%S-'),dir=base)); self.events=[]; self.require_report=False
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
        try:
            (self.path/'inventory.json').write_text(json.dumps(quality.inventory(ROOT),indent=2),encoding='utf-8')
        except OSError as e: self.events.append(dict(inventory_error=str(e)))
        data=dict(code=int(code),message=message,events=self.events,report='PENDING')
        file=self.path/'session.json'
        data['report']='SUCCESS'
        file.write_text(json.dumps(data,indent=2),encoding='utf-8')
        try: report(self.path)
        except Exception as e:
            data['report']='FAIL'; data['report_error']=str(e)
            if self.require_report and not code: code=Error.REPORT; message=str(e)
            data.update(code=int(code),message=message)
            file.write_text(json.dumps(data,indent=2),encoding='utf-8')
        print(f'[{"OK" if not code else "FAIL"}] {message} | PGR-{int(code):02d}')
        print('Logs:',self.path.relative_to(ROOT))
        print('[REPORT] JSON: OK | PDF:',data['report'])
        return int(code)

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
def comparison(s,name,expected,actual,match=None):
    status='UNKNOWN' if expected is None or actual is None else 'PASS' if (match if match is not None else expected==actual) else 'FAIL'
    s.events.append(dict(tool=name,expected=expected,actual=actual,status=status))
    if status!='PASS': print(f'[TOOLS] {name}: {status} | expected={expected} actual={actual}')

def doctor(s,target):
    cc=tool('g++'); version=s.run([cc,'-dumpfullversion'],Error.DEPENDENCY); machine=s.run([cc,'-dumpmachine'],Error.DEPENDENCY)
    print(f'[ENV] GCC {version} | {machine} | {target}')
    declared=(ROOT/'build/TOOLS.txt').read_text(encoding='utf-8-sig')
    expected=re.search(r'^GCC\s+(\S+)',declared,re.M)
    comparison(s,'GCC',expected.group(1) if expected else None,version)
    comparison(s,'Python minimum','3.10', '.'.join(map(str,sys.version_info[:3])),sys.version_info >= (3,10))
    for label, executable in [('GIT','git'),('PKG-CONFIG','pkg-config')]:
        match=re.search(r'^'+label+r'\s+(\S+)',declared,re.M)
        actual=s.run([tool(executable),'--version'],Error.DEPENDENCY).split()[-1] if shutil.which(executable) else None
        comparison(s,label,match.group(1) if match else None,actual)
    inc=[]; libs=['-luser32','-lgdi32']; gtk_version=None
    if target=='gtk':
        pc=tool('pkg-config'); gtk_version=s.run([pc,'--modversion','gtk4'],Error.DEPENDENCY); inc=shlex.split(s.run([pc,'--cflags','gtk4'],Error.DEPENDENCY)); libs=shlex.split(s.run([pc,'--libs','gtk4'],Error.DEPENDENCY))
        print('[ENV] GTK',gtk_version)
        match=re.search(r'^GTK4\s+(\S+)',declared,re.M)
        expected=match.group(1) if match and match.group(1)!='OK' else None
        comparison(s,'GTK4',expected,gtk_version)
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
    state=ROOT/f'build/state/{target}.json'; state.parent.mkdir(parents=True,exist_ok=True)
    previous=json.loads(state.read_text()) if state.exists() else {}
    source_digest=hashlib.sha256(json.dumps(quality.inventory(ROOT),sort_keys=True).encode()).hexdigest()
    tmp=state.with_suffix('.tmp'); tmp.write_text(json.dumps(dict(version=version,artifact=str(out.relative_to(ROOT)),sha256=digest,source_sha256=source_digest,build='SUCCESS',run='NOT_RUN',test='NOT_RUN',last_successful_run=previous.get('last_successful_run'),session=str(s.path.relative_to(ROOT))),indent=2)); os.replace(candidate,out); os.replace(tmp,state)
    print('[ARTIFACT]',out.relative_to(ROOT))

def run(s,target):
    p=ROOT/f'bin/{target}/main.exe'
    if not p.is_file(): raise Failure(Error.STATE,'Build first')
    state=ROOT/f'build/state/{target}.json'
    data=json.loads(state.read_text()) if state.exists() else {}
    if data.get('sha256')!=hashlib.sha256(p.read_bytes()).hexdigest(): raise Failure(Error.STATE,'Artifact does not match recorded build')
    print('[RUN] Close window to finish')
    try:
        s.run([str(p)],Error.RUN,timeout=None); data['run']='SUCCESS'; data['last_successful_run']={'sha256':data['sha256'],'session':str(s.path.relative_to(ROOT))}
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
from pdf_report import report
def unit_tests(s):
    cc=tool('g++')
    tests=sorted((ROOT/'tests').rglob('*_test.cpp'))
    if not tests: raise Failure(Error.TEST,'No C++ unit tests')
    for i,test in enumerate(tests):
        exe=s.path/f'unit-{i}.exe'
        s.run([cc,'-std=c++17','-Wall','-Wextra','-Werror','-UNDEBUG',compiler_path(test),'-o',compiler_path(exe)],Error.TEST)
        s.run([str(exe)],Error.TEST)
    s.run([sys.executable,'-m','unittest','discover','-s','tests','-p','test_*.py'],Error.TEST)
    (s.path/'test-result.json').write_text(json.dumps({'status':'PASS','source_sha256':hashlib.sha256(json.dumps(quality.inventory(ROOT),sort_keys=True).encode()).hexdigest(),'artifact_tested':False}),encoding='utf-8')
    print(f'[TEST] {len(tests)} C++ test programs + Python unittest: PASS')
def check_project(s,targets):
    issues=[]
    def check(name,fn):
        try: fn(); s.events.append(dict(check=name,status='PASS')); print(f'[CHECK] {name}: PASS')
        except Failure as e: issues.append(e); s.events.append(dict(check=name,status='FAIL',message=str(e),code=int(e.code))); print(f'[CHECK] {name}: FAIL ({e})')
        except (OSError,ValueError,KeyError,TypeError) as e: issues.append(Failure(Error.STATE,str(e))); s.events.append(dict(check=name,status='FAIL',message=str(e),code=10)); print(f'[CHECK] {name}: FAIL ({e})')
    def structure():
        missing=quality.structure(ROOT)
        if missing: raise Failure(Error.STATE,'Missing: '+', '.join(missing))
        config()
    def hashes():
        diff=quality.verify(ROOT)
        (s.path/'checksums.log').write_text(json.dumps({'actual':quality.inventory(ROOT),'difference':diff},indent=2),encoding='utf-8')
        if diff is None: raise Failure(Error.STATE,'UNKNOWN: no baseline; review then run main.bat baseline')
        if any(diff.values()): raise Failure(Error.STATE,'Checksum differences: '+json.dumps(diff))
    def artifact(t):
        p=ROOT/f'bin/{t}/main.exe'; state=ROOT/f'build/state/{t}.json'
        if not p.is_file() or not state.is_file(): raise Failure(Error.STATE,'UNKNOWN: no recorded artifact')
        if json.loads(state.read_text()).get('sha256')!=hashlib.sha256(p.read_bytes()).hexdigest(): raise Failure(Error.STATE,'Artifact checksum mismatch')
    check('structure/config',structure); check('source SHA-256',hashes)
    for t in targets:
        check('toolchain '+t,lambda t=t: doctor(s,t)); check('artifact '+t,lambda t=t: artifact(t))
    check('unit tests',lambda: unit_tests(s))
    if issues: raise issues[0]

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('command',nargs='?',default='winapi',choices=['winapi','gtk','build','run','doctor','test','repo','report','status','help','check','baseline','verify']); ap.add_argument('target',nargs='?',default='winapi',choices=['winapi','gtk','all']); ap.add_argument('-n',type=int,default=10); ap.add_argument('-q',action='store_true'); ap.add_argument('-t',default='TODO.md'); 
    try: a=ap.parse_args()
    except SystemExit as e: return 0 if e.code==0 else 1
    if a.command=='help': ap.print_help(); return 0
    if a.n<1 or a.n>1000: print('[FAIL] -n must be 1..1000'); return 1
    s=Session(); s.require_report=a.command in ('report','verify'); code=Error.OK; message='Completed'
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
            unit_tests(s)
        elif a.command=='baseline':
            missing=quality.structure(ROOT)
            if missing: raise Failure(Error.STATE,'Missing: '+', '.join(missing))
            quality.baseline(ROOT); print('[HASH] Baseline explicitly updated')
        elif a.command=='check':
            check_project(s,targets)
        elif a.command=='verify':
            check_project(s,targets)
            for t in targets: build(s,t)
            check_project(s,targets)
            print('[VERIFY] Manual GUI runs and negative tests remain separate')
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
    return s.finish(code,message)
if __name__=='__main__': sys.exit(main())
