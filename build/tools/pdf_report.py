"""Dependency-free PDF 1.4 writer for diagnostic text. Unicode is escaped losslessly."""
import json, re, textwrap
from pathlib import Path


def write_pdf(path, sections):
    rows=[]
    for title, body in sections:
        rows.append((title, 'heading'))
        for line in str(body).splitlines() or ['']:
            line=line.encode('ascii','backslashreplace').decode('ascii').expandtabs(4)
            line=''.join(c if 32<=ord(c)<127 else '\\x%02x'%ord(c) for c in line)
            for part in textwrap.wrap(line, 100, replace_whitespace=False, drop_whitespace=False) or ['']:
                rows.append((part,'error' if re.search(r'\b(?:FAIL|error|fatal|TIMEOUT)\b',part,re.I) else 'warning' if re.search(r'\bwarn(?:ing)?\b',part,re.I) else 'normal'))
        rows.append(('', 'normal'))
    pages=[rows[i:i+52] for i in range(0,len(rows),52)] or [[]]
    objects=[b'<< /Type /Catalog /Pages 2 0 R >>', b'', b'<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>']
    def literal(t): return '('+t.replace('\\','\\\\').replace('(','\\(').replace(')','\\)')+')'
    kids=[]
    for index,page in enumerate(pages,1):
        commands=['0.12 0.18 0.26 rg','BT /F1 12 Tf 36 805 Td (PGR / Diagnostic report) Tj ET']
        for i,(line,kind) in enumerate(page):
            color={'heading':'0.1 0.25 0.5','error':'0.75 0.1 0.1','warning':'0.6 0.35 0','normal':'0.12 0.12 0.12'}[kind]
            line=line.encode('ascii','backslashreplace').decode('ascii')
            commands.append(f'{color} rg BT /F1 8.5 Tf 36 {780-i*14} Td {literal(line)} Tj ET')
        commands.append(f'0.3 0.3 0.3 rg BT /F1 9 Tf 36 30 Td (Page {index} / {len(pages)}) Tj ET')
        stream='\n'.join(commands).encode('ascii'); n=len(objects)+1; kids.append(f'{n} 0 R')
        objects.extend([f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 3 0 R >> >> /Contents {n+1} 0 R >>'.encode(),f'<< /Length {len(stream)} >>\nstream\n'.encode()+stream+b'\nendstream'])
    objects[1]=f'<< /Type /Pages /Count {len(kids)} /Kids [{" ".join(kids)}] >>'.encode()
    data=bytearray(b'%PDF-1.4\n%\xe2\xe3\xcf\xd3\n'); offsets=[0]
    for i,obj in enumerate(objects,1):
        offsets.append(len(data)); data.extend(f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n')
    start=len(data); data.extend(f'xref\n0 {len(offsets)}\n0000000000 65535 f \n'.encode())
    for offset in offsets[1:]: data.extend(f'{offset:010d} 00000 n \n'.encode())
    data.extend(f'trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode())
    tmp=path.with_suffix('.tmp'); tmp.write_bytes(data); tmp.replace(path)


def report(path):
    data=json.loads((path/'session.json').read_text(encoding='utf-8'))
    sections=[('Session result',json.dumps(data,indent=2,ensure_ascii=False))]
    diagnostics=[]
    for p in sorted(path.glob('*.log')):
        for line in p.read_bytes().decode('utf-8','backslashreplace').splitlines():
            if re.search(r'\b(?:fatal error|error|warning):|undefined reference|TIMEOUT',line,re.I): diagnostics.append(f'{p.name}: {line}')
    sections.append(('Compiler diagnostics (heuristic)','\n'.join(diagnostics) or 'No matching lines; not proof of success.'))
    for p in sorted(path.glob('*.json')):
        if p.name!='session.json': sections.append((p.name,p.read_text(encoding='utf-8')))
    for p in sorted(path.glob('*.log')): sections.append((p.name,p.read_bytes().decode('utf-8','backslashreplace')))
    write_pdf(path/'report.pdf',sections)
