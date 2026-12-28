#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""시험용 서버: 웹 파일을 http://localhost:8977/hisbooks/ 로 내보냄. 운영 서버는 부르지 않음(연습 자료로만 열림).

  python3 serve.py <웹 폴더> <내놓을 폴더> [문 번호]

파일은 고치지 않고 내보낼 때만 바꿈:
  · class.html 은 늘 연습 자료(demo=1)로 염
  · 서버 주소는 이 기계 안의 빈 자리로 바꿈
  · class.html 이 열리면 음성 인식 이름이 있는지(speech-web.txt) · 밝기를 어떻게 보는지(scheme-web.txt) 적어 둠
  · 연습 자료에 정해진 설치 코드 한 줄을 넣음(김하늘)
/__host/… 는 화면 시험이 부르는 길: 클립보드 · 알림 · 주소 열기 · 그림 저장(시뮬레이터 번호는 <내놓을 폴더>/.udid)
/__host/ui 에 dark · light 를 보내면 기기의 밝기를 바꾸고 지금 값을 돌려줌(빈 글 = 읽기만) · /__host/board = 기기의 클립보드 글 · /__host/read/이름 = 남긴 글
/__host/web 에 ok · 503 · slow 를 보내면 그 뒤로 웹이 멀쩡함 · 고장 쪽 · 40초 늦음
"""
import http.server
import json
import os
import re
import socketserver
import subprocess
import sys
import tempfile
import time
import urllib.parse

CODE = '0123456789abcdef0123456789abcdef'
APP = 'io.github.goodmannerboy.hisclass'
SPOT = "    o.i = ivBy(d.inv, 'ch', kh('inv:' + code));\n"
SEED = ("    if (code === '" + CODE + "' && !ivBy(d.inv, 'ch', kh('inv:' + code))) d.inv.push({ id: '5eed1000-0000-4000-8000-000000000001', "
        "ch: kh('inv:' + code), sid: 's1001|김하늘', test: false, made_by: '', made_at: pgts(nowMs()), exp_at: pgts(nowMs() + 9e8), off_at: null });\n")

SPEECH = ("<script>try{fetch('/__host/shot/speech-web.txt',{method:'POST',body:('webkitSpeechRecognition' in window)?'있음':'없음'})"
          ".catch(function(){})}catch(e){}"
          "setTimeout(function(){try{var s=null;try{s=localStorage['lec-scheme']||null}catch(e){}"
          "fetch('/__host/shot/scheme-web.txt',{method:'POST',body:JSON.stringify({web:matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light',"
          "app:window.__hcStyle||'',cls:document.documentElement.className,scheme:s})}).catch(function(){})}catch(e){}},1200)</script>")


def dress(name, raw, port):
    """내보낼 글을 바꿈(글 파일만)"""
    s = raw.decode('utf-8')
    s = re.sub(r'https://[a-z0-9]+\.supabase\.co', 'http://localhost:%d/__none' % port, s)
    if name == 'class-mock.js':
        if s.replace('\r\n', '\n').count(SPOT) != 1:
            raise SystemExit('연습 자료에서 설치 코드를 넣을 자리를 못 찾음(웹이 바뀜)')
        s = s.replace('\r\n', '\n').replace(SPOT, SEED + SPOT)
    return s.encode('utf-8')


def make(site, out, port):
    kinds = {'.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8',
             '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.webp': 'image/webp',
             '.woff2': 'font/woff2', '.mp3': 'audio/mpeg', '.webmanifest': 'application/manifest+json', '.ico': 'image/x-icon'}
    site = os.path.realpath(site)
    mood = {'v': 'ok'}

    def simctl(*a, **k):
        with open(os.path.join(out, '.udid')) as f:
            udid = f.read().strip()
        r = subprocess.run(['xcrun', 'simctl', a[0], udid] + list(a[1:]), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60, **k)
        return r.returncode, r.stdout.decode('utf-8', 'replace')

    class H(http.server.BaseHTTPRequestHandler):
        def put(self, code, body=b'', kind='text/plain; charset=utf-8', extra=None):
            self.send_response(code)
            self.send_header('Content-Type', kind)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            if self.command != 'HEAD':
                self.wfile.write(body)

        def do_GET(self):
            u = urllib.parse.urlsplit(self.path)
            if not u.path.startswith('/hisbooks/'):
                return self.put(404)
            name = urllib.parse.unquote(u.path[len('/hisbooks/'):])
            if mood['v'] == '503':
                return self.put(503, b'<h1>503</h1>', 'text/html; charset=utf-8')
            if mood['v'] == 'slow':
                time.sleep(40)
            if name == 'class.html' and not re.search(r'(^|&)demo=1(&|$)', u.query):
                q = (u.query + '&' if u.query else '') + 'demo=1&push=on'
                return self.put(302, extra={'Location': '/hisbooks/class.html?' + q})
            p = os.path.realpath(os.path.join(site, name))
            if not p.startswith(site + os.sep) or not os.path.isfile(p):
                return self.put(404)
            with open(p, 'rb') as f:
                raw = f.read()
            ext = os.path.splitext(p)[1].lower()
            if ext in ('.html', '.js'):
                raw = dress(name, raw, port)
            if out and name == 'class.html':
                raw = raw.replace(b'<head>', b'<head>' + SPEECH.encode('utf-8'), 1)
            self.put(200, raw, kinds.get(ext, 'application/octet-stream'))

        do_HEAD = do_GET

        def do_POST(self):
            body = self.rfile.read(int(self.headers.get('Content-Length') or 0))
            what = urllib.parse.urlsplit(self.path).path
            try:
                if what.startswith('/__host/shot/'):
                    name = re.sub(r'[^A-Za-z0-9._-]', '', what.rsplit('/', 1)[1])
                    with open(os.path.join(out, name), 'wb') as f:
                        f.write(body)
                    return self.put(200, b'0')
                if what.startswith('/__host/read/'):
                    with open(os.path.join(out, re.sub(r'[^A-Za-z0-9._-]', '', what.rsplit('/', 1)[1])), 'rb') as f:
                        return self.put(200, f.read())
                if what == '/__host/web':
                    mood['v'] = body.decode('utf-8')
                    return self.put(200, b'0')
                if what == '/__host/paste':
                    code, text = simctl('pbcopy', input=body)
                elif what == '/__host/board':
                    code, text = simctl('pbpaste')
                elif what == '/__host/ui':
                    if body in (b'dark', b'light'):
                        code, text = simctl('ui', 'appearance', body.decode('utf-8'))
                        time.sleep(1)
                    code, text = simctl('ui', 'appearance')
                elif what == '/__host/openurl':
                    code, text = simctl('openurl', body.decode('utf-8'))
                elif what == '/__host/push':
                    with tempfile.NamedTemporaryFile('wb', suffix='.apns', delete=False) as f:
                        f.write(json.dumps(json.loads(body.decode('utf-8')), ensure_ascii=False).encode('utf-8'))
                    code, text = simctl('push', APP, f.name)
                    os.unlink(f.name)
                else:
                    return self.put(404)
                self.put(200 if code == 0 else 500, (str(code) + ' ' + text).encode('utf-8'))
            except Exception as e:
                self.put(500, repr(e).encode('utf-8'))

        def log_message(self, fmt, *a):
            if out:
                with open(os.path.join(out, 'serve.txt'), 'a', encoding='utf-8') as f:
                    f.write((fmt % a) + '\n')

    class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
        daemon_threads = True

    with open(os.path.join(site, 'class-mock.js'), 'rb') as f:
        dress('class-mock.js', f.read(), port)   # 자리를 못 찾으면 여기서 멈춤
    return S(('127.0.0.1', port), H)


if __name__ == '__main__':
    os.makedirs(sys.argv[2], exist_ok=True)
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 8977
    make(sys.argv[1], sys.argv[2], n).serve_forever()
