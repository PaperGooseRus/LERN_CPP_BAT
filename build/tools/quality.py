"""Project structure and explicit SHA-256 baseline. Standard library only."""
import hashlib, json, pathlib, os
EXCLUDED = {'.git','.venv','logs','obj','bin','state','__pycache__'}
REQUIRED = ['main.bat','check.bat','repo.bat','main.cpp','core/error.hpp','gui/winapi/app.cpp','gui/winapi/app.hpp','gui/gtk/app.cpp','gui/gtk/app.hpp','build/tools/bootstrap.py','build/tools/driver.py','build/tools/quality.py','build/tools/pdf_report.py','tests/test_pdf.py','build/tools/requirements.txt','tests/error_test.cpp','tests/test_quality.py','.vscode/settings.json','.gitignore'] + ['build/version/'+n+'.txt' for n in ('MAJOR','MINOR','PATCH','RC')] + ['build/compiler/FLAG_'+n+'.txt' for n in ('STANDARD','DEBUGGING','OPTIMIZATION','OTHER','WARNINGS','LINKING')]
def structure(root):
    return [p for p in REQUIRED if not (root/p).is_file()]
def inventory(root):
    result = {}
    paths = []
    for directory, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in EXCLUDED and not (pathlib.Path(directory)/d).is_symlink())
        paths.extend(pathlib.Path(directory)/f for f in files)
    for p in sorted(paths):
        rel = p.relative_to(root)
        if any(x in EXCLUDED for x in rel.parts) or p.is_symlink() or not p.is_file(): continue
        if rel.as_posix() in ('build/checksums.json','build/STATE.txt','build/BUILD_STATUS.txt'): continue
        if p.suffix.lower() not in ('.cpp','.c','.h','.hpp','.bat','.py','.json','.txt','.md') and p.name != '.gitignore': continue
        result[rel.as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    return result
def compare(expected, actual):
    return {'missing': sorted(expected.keys()-actual.keys()), 'added': sorted(actual.keys()-expected.keys()), 'changed': sorted(k for k in expected.keys() & actual.keys() if expected[k]!=actual[k])}
def baseline(root):
    p=root/'build/checksums.json'; tmp=p.with_suffix('.tmp'); tmp.write_text(json.dumps({'schema':1,'sha256':inventory(root)},indent=2),encoding='utf-8'); tmp.replace(p)
def verify(root):
    p=root/'build/checksums.json'
    if not p.is_file(): return None
    data=json.loads(p.read_text(encoding='utf-8'))
    if data['schema']!=1 or not isinstance(data['sha256'],dict): raise ValueError('Invalid checksum baseline')
    return compare(data['sha256'],inventory(root))
