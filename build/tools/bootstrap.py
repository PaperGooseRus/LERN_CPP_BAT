"""Prepare a local venv, with explicit executable checks and diagnostics."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
ENV = ROOT / 'build' / '.venv'
REQ = ROOT / 'build' / 'tools' / 'requirements.txt'
def find_python():
    # MSYS2 UCRT64 uses bin even when os.name == 'nt'.
    for relative in ('Scripts/python.exe', 'bin/python.exe', 'bin/python', 'bin/python3'):
        candidate = ENV / relative
        if candidate.is_file():
            return candidate
    return None

def main():
    if sys.version_info < (3, 10):
        print('[FAIL] Python 3.10+ required | PGR-03'); return 3
    os.chdir(ROOT)
    env = os.environ.copy()
    for key in ('PYTHONHOME', 'PYTHONPATH', 'VIRTUAL_ENV', '__PYVENV_LAUNCHER__'):
        env.pop(key, None)
    env['PYTHONNOUSERSITE'] = '1'
    def run(stage, args, quiet=False):
        args = [str(x) for x in args]
        try:
            return subprocess.run(args, cwd=ROOT, env=env,
                stdout=subprocess.DEVNULL if quiet else None,
                stderr=subprocess.DEVNULL if quiet else None).returncode
        except OSError as exc:
            print(f'[FAIL] {stage}: {exc}\n  executable: {args[0]}\n  exists: {Path(args[0]).is_file()}\n  command: {args!r} | PGR-03', flush=True)
            return 3
    if not REQ.is_file():
        print(f'[FAIL] Missing requirements: {REQ} | PGR-03'); return 3
    PY = find_python()
    if PY is None:
        print('[ENV] Creating local Python environment', flush=True)
        rc = run('venv creation', [sys.executable, '-m', 'venv', '--without-pip', ENV.relative_to(ROOT)])
        if rc: return 3
        PY = find_python()
    if PY is None:
        print(f'[FAIL] No venv interpreter in {ENV}/Scripts or bin | PGR-03'); return 3
    print(f'[ENV] Python: {PY.relative_to(ROOT)}', flush=True)
    if run('venv interpreter', [PY, '-c', 'import sys, pathlib; assert sys.prefix != sys.base_prefix; assert pathlib.Path(sys.prefix).resolve() == pathlib.Path(sys.argv[1]).resolve()' , ENV]):
        print('[HINT] Existing venv is unusable; rename build\\.venv and retry.'); return 3
    return run('build driver', [PY, ROOT/'build/tools/driver.py', *sys.argv[1:]])

if __name__ == '__main__':
    try: sys.exit(main())
    except (OSError, ValueError) as exc:
        print(f'[FAIL] Environment: {exc} | PGR-03'); sys.exit(3)
