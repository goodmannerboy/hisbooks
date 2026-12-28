# -*- coding: utf-8 -*-
"""스토어에 올릴 묶음(.aab)에 올리기 열쇠로 서명한다. 자바 없이 파이썬과 openssl 만 쓴다.
  python3 sign.py new   <열쇠 폴더>                        열쇠와 증명서 만들기(이미 있으면 멈춤)
  python3 sign.py sign  <서명 없는.aab> <나갈.aab> <열쇠 폴더>
  python3 sign.py check <서명한.aab> [서명 전.aab]           모든 파일의 값과 서명을 다시 셈
열쇠 폴더는 저장소 밖에 둔다. 서명 방식은 jarsigner 와 같은 꼴(SHA-256 · RSA)."""
import base64, hashlib, subprocess, sys, tempfile, zipfile
from pathlib import Path

for s in (sys.stdout, sys.stderr):
    s.reconfigure(encoding='utf-8', errors='replace')
KEY, CERT, NAME = 'upload-key.pem', 'upload-cert.pem', 'UPLOAD'
OWN = ('.SF', '.RSA', '.DSA', '.EC')


def stop(t):
    sys.exit('멈춤 · ' + t)


def ssl(*a, stdin=None):
    r = subprocess.run(['openssl', *map(str, a)], input=stdin, capture_output=True)
    if r.returncode:
        stop('openssl ' + a[0] + ' · ' + r.stderr.decode('utf-8', 'replace')[-300:])
    return r.stdout


def b64(b):
    return base64.b64encode(hashlib.sha256(b).digest()).decode()


def line(k, v):
    """한 줄은 72바이트까지, 넘치면 다음 줄을 빈칸으로 시작해 잇는다."""
    b = f'{k}: {v}'.encode('utf-8')
    out, b = b[:72], b[72:]
    while b:
        out, b = out + b'\r\n ' + b[:71], b[71:]
    return out + b'\r\n'


def signer(n):
    u = n.upper()
    return u.startswith('META-INF/') and '/' not in u[9:] and (u == 'META-INF/MANIFEST.MF' or u.endswith(OWN) or u.startswith('META-INF/SIG-'))


def files(z):
    names = [i.filename for i in z.infolist() if not i.is_dir()]
    if len(names) != len(set(names)):
        stop('같은 이름의 파일이 둘 있음')
    return names


def new(d):
    d = Path(d)
    if (d / KEY).exists() or (d / CERT).exists():
        stop('이 폴더에 열쇠가 이미 있음')
    d.mkdir(parents=True, exist_ok=True)
    ssl('genpkey', '-algorithm', 'RSA', '-pkeyopt', 'rsa_keygen_bits:4096', '-out', d / KEY)
    with tempfile.TemporaryDirectory() as t:
        c = Path(t) / 'c.cnf'
        c.write_text('[req]\nprompt=no\ndistinguished_name=n\nx509_extensions=x\n[n]\nCN=HisClass Upload\n[x]\nsubjectKeyIdentifier=hash\n', encoding='ascii')
        ssl('req', '-x509', '-new', '-sha256', '-days', '10950', '-key', d / KEY, '-out', d / CERT, '-config', c)
    print('만듦 ·', show(d / CERT))


def show(cert):
    t = ssl('x509', '-in', cert, '-noout', '-enddate', '-fingerprint', '-sha256').decode().split('\n')
    return ' · '.join(x.strip() for x in t if x.strip())


def sign(src, dst, d):
    d = Path(d)
    src, dst = Path(src), Path(dst)
    if src.resolve() == dst.resolve():
        stop('나갈 이름이 같음')
    with zipfile.ZipFile(src) as z:
        names = files(z)
        if [n for n in names if signer(n)]:
            stop('이미 서명이 들어 있음')
        head = line('Manifest-Version', '1.0') + line('Created-By', 'HisClass sign.py') + b'\r\n'
        part = [line('Name', n) + line('SHA-256-Digest', b64(z.read(n))) + b'\r\n' for n in names]
        man = head + b''.join(part)
        sf = (line('Signature-Version', '1.0') + line('SHA-256-Digest-Manifest-Main-Attributes', b64(head)) +
              line('SHA-256-Digest-Manifest', b64(man)) + line('Created-By', 'HisClass sign.py') + b'\r\n' +
              b''.join(line('Name', n) + line('SHA-256-Digest', b64(p)) + b'\r\n' for n, p in zip(names, part)))
        rsa = ssl('cms', '-sign', '-binary', '-noattr', '-md', 'sha256', '-signer', d / CERT, '-inkey', d / KEY, '-outform', 'DER', stdin=sf)
        with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as o:
            for n, b in ((f'META-INF/MANIFEST.MF', man), (f'META-INF/{NAME}.SF', sf), (f'META-INF/{NAME}.RSA', rsa)):
                o.writestr(zipfile.ZipInfo(n, (1980, 1, 1, 0, 0, 0)), b, zipfile.ZIP_DEFLATED)
            for i in z.infolist():
                if i.is_dir():
                    continue
                k = zipfile.ZipInfo(i.filename, max(i.date_time, (1980, 1, 1, 0, 0, 0)))
                k.external_attr = i.external_attr
                o.writestr(k, z.read(i.filename), i.compress_type)
    print('서명함 ·', dst.name, dst.stat().st_size, 'B ·', len(names), '개')


def sections(b):
    out = []
    for s in b.replace(b'\r\n ', b'').split(b'\r\n\r\n'):
        if s:
            out.append(dict(x.decode('utf-8').split(': ', 1) for x in s.split(b'\r\n') if x))
    return out


def check(f, before=None):
    with zipfile.ZipFile(f) as z, tempfile.TemporaryDirectory() as t:
        names = files(z)
        man, sf, rsa = (z.read('META-INF/' + n) for n in ('MANIFEST.MF', NAME + '.SF', NAME + '.RSA'))
        rows = {s['Name']: s['SHA-256-Digest'] for s in sections(man)[1:]}
        real = [n for n in names if not signer(n)]
        if set(rows) != set(real):
            stop('목록과 파일이 다름')
        bad = [n for n in real if b64(z.read(n)) != rows[n]]
        if bad:
            stop('값이 다른 파일 ' + str(bad[:3]))
        if sections(sf)[0].get('SHA-256-Digest-Manifest') != b64(man):
            stop('목록의 값이 다름')
        if any(len(x) > 72 for x in (man + sf).split(b'\r\n')):
            stop('72바이트를 넘는 줄')
        t = Path(t)
        (t / 's').write_bytes(sf); (t / 'r').write_bytes(rsa)
        ssl('cms', '-verify', '-binary', '-inform', 'DER', '-in', t / 'r', '-content', t / 's', '-noverify', '-signer', t / 'c', '-out', t / 'o')
        if before:
            with zipfile.ZipFile(before) as a:
                if files(a) != real or any(a.read(n) != z.read(n) for n in real):
                    stop('서명 전 묶음과 알맹이가 다름')
        print('맞음 ·', len(real), '개' + (' · 서명 전과 알맹이 같음' if before else '') + ' ·', show(t / 'c'))


if __name__ == '__main__':
    a = sys.argv[1:]
    do = {'new': (new, 1, 1), 'sign': (sign, 3, 3), 'check': (check, 1, 2)}.get(a[0] if a else '')
    if not do or not do[1] <= len(a) - 1 <= do[2]:
        sys.exit(__doc__)
    do[0](*a[1:])
