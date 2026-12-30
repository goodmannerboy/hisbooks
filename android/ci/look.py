"""가상 폰을 들여다보는 도구(파이썬 기본 것만 씀).

  look.py shot 그림.png          화면을 찍고 «white=… top=… mid=… light=…» 한 줄(light = 점들의 가운데 밝기 0~1)
  look.py task 앱번호            dumpsys activity activities 를 받아 우리 일감 안의 화면들을 한 줄씩
  look.py bar                    화면 글(uiautomator)을 받아 크롬 주소 줄이 보이면 yes
  look.py find 이름표식          화면 글에서 그 표식(정규식)이 붙은 칸의 가운데 «x y»
  look.py words                  화면 글(uiautomator)을 받아 보이는 글을 «이름표 | 글 | 자리» 한 줄씩
  look.py word 글                화면 글에서 그 글(정규식)이 보이는 칸의 가운데 «x y»
  look.py urls                   크롬에 열린 주소들
  look.py list                   크롬이 알려 주는 것 모두(갈래와 주소)
  look.py eval 주소조각 식 [press]   그 쪽에서 식을 돌린 값(쪽이 보일 때까지 30초 기다림 · press = 손으로 누른 것으로 침)
"""
import base64
import html
import http.client
import json
import os
import re
import socket
import struct
import subprocess
import sys
import time
import zlib

PORT = 9222
WAIT = 30
ASK = 5


def shot(path):
    raw = subprocess.run(['adb', 'exec-out', 'screencap'], capture_output=True, timeout=40).stdout
    w, h = struct.unpack('<II', raw[:8])
    px = raw[len(raw) - w * h * 4:]
    rows = bytearray()
    for y in range(h):
        row = px[y * w * 4:(y + 1) * w * 4]
        rgb = bytearray(w * 3)
        rgb[0::3], rgb[1::3], rgb[2::3] = row[0::4], row[1::4], row[2::4]
        rows += b'\0' + rgb

    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))

    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
                + chunk(b'IDAT', zlib.compress(bytes(rows), 6)) + chunk(b'IEND', b''))

    def at(x, y):
        i = (y * w + x) * 4
        return tuple(px[i:i + 3])

    dots = [at(x, y) for y in range(0, h, 24) for x in range(0, w, 24)]
    white = sum(1 for d in dots if min(d) >= 252) / len(dots)
    most = max(set(dots), key=dots.count)
    lights = sorted((0.299 * d[0] + 0.587 * d[1] + 0.114 * d[2]) / 255 for d in dots)
    print('white=%.2f top=#%02X%02X%02X mid=#%02X%02X%02X light=%.2f' % ((white,) + at(4, 4) + most + (lights[len(lights) // 2],)))


def task(pkg):
    """우리 이름의 일감(Task) 안에 놓인 화면(ActivityRecord)."""
    seen, ours = [], False
    for line in sys.stdin.read().splitlines():
        if re.search(r'\* Task\{', line):
            ours = re.search(r'A=(?:\d+:)?' + re.escape(pkg) + r'(?=[\s}])', line) is not None
        m = re.search(r'\* Hist\s+#\d+: ActivityRecord\{(\S+) \S+ (\S+)', line)
        if m and ours and m.groups() not in seen:
            seen.append(m.groups())
    print('\n'.join(name for _, name in seen))


def nodes():
    for m in re.finditer(r'<node [^>]*>', sys.stdin.read()):
        n = m.group(0)
        i = re.search(r'resource-id="([^"]*)"', n)
        b = re.search(r'bounds="\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]"', n)
        if i and b:
            yield i.group(1), [int(v) for v in b.groups()]


def bar():
    ids = r'com\.android\.chrome:id/(url_bar|title_url_container|location_bar)$'
    print('yes' if any(re.match(ids, i) and b[3] > b[1] for i, b in nodes()) else 'no')


def find(mark):
    for i, b in nodes():
        if re.search(mark, i):
            print((b[0] + b[2]) // 2, (b[1] + b[3]) // 2)
            return


def words(want=None):
    for m in re.finditer(r'<node [^>]*>', sys.stdin.read()):
        def of(k, n=m.group(0)):
            v = re.search(' ' + k + r'="([^"]*)"', n)
            return html.unescape(v.group(1)) if v else ''
        t = of('text') or of('content-desc')
        if want is not None:
            n = [int(v) for v in re.findall(r'-?\d+', of('bounds'))]
            if t and len(n) == 4 and re.search(want, t):
                print((n[0] + n[2]) // 2, (n[1] + n[3]) // 2)
                return
        elif t:
            print(of('resource-id').split('/')[-1] or '-', '|', t.replace('\n', ' '), '|', of('bounds'),
                  '| 단추' if of('clickable') == 'true' else '')


def get(path):
    c = http.client.HTTPConnection('localhost', PORT, timeout=10)
    c.request('GET', path)
    return json.loads(c.getresponse().read())


def call(ws, method, params, wait):
    """ws 주소에 붙어 한 가지를 시키고 답을 받음. 못 받으면 OSError."""
    path = re.sub(r'^ws://[^/]+', '', ws)
    with socket.create_connection(('localhost', PORT), timeout=wait) as s, s.makefile('rb') as f:
        s.sendall(('GET %s HTTP/1.1\r\nHost: localhost:%d\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n'
                   'Sec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n'
                   % (path, PORT, base64.b64encode(os.urandom(16)).decode())).encode())
        if b' 101 ' not in f.readline():
            raise ConnectionError('크롬이 잇기를 받지 않음')
        while f.readline().strip():
            pass
        body = json.dumps({'id': 1, 'method': method, 'params': params}).encode()
        size = (struct.pack('>BB', 0x81, 0x80 | len(body)) if len(body) < 126
                else struct.pack('>BBH', 0x81, 0x80 | 126, len(body)))
        mask = os.urandom(4)
        s.sendall(size + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(body)))

        def read(n):
            data = f.read(n)
            if len(data) < n:
                raise ConnectionError('크롬이 끊음')
            return data

        text = b''
        while True:
            a, n = read(2)
            n &= 0x7F
            if n == 126:
                n = struct.unpack('>H', read(2))[0]
            elif n == 127:
                n = struct.unpack('>Q', read(8))[0]
            data = read(n)
            if a & 0x0F == 8:
                raise ConnectionError('크롬이 끊음')
            if a & 0x0F > 2:
                continue
            text += data
            if not a & 0x80:
                continue
            got = json.loads(text)
            text = b''
            if got.get('id') == 1:
                return got.get('result', {})


def ask(page):
    """옛 크롬은 주소를 비워 보내기도 함 → 그 쪽에 붙어 묻고, 답이 없으면 브라우저에 물음."""
    page.setdefault('webSocketDebuggerUrl', 'ws://localhost/devtools/page/%s' % page.get('id'))
    try:
        r = call(page['webSocketDebuggerUrl'], 'Runtime.evaluate', {
            'expression': "location.href+' '+document.visibilityState", 'returnByValue': True}, ASK)
        page['url'], page['how'] = (r.get('result', {}).get('value') or ' ').split(' ')
    except (OSError, ValueError):
        pass
    if page['url'] not in ('', 'about:blank'):
        return
    try:
        infos = call(get('/json/version')['webSocketDebuggerUrl'], 'Target.getTargets', {}, ASK)['targetInfos']
    except (OSError, http.client.HTTPException, ValueError, KeyError):
        return
    for i in infos:
        if i.get('targetId') == page.get('id') and i.get('url'):
            page['url'], page['how'] = i['url'], '브라우저가 답함'


def targets():
    found = get('/json/list')
    for p in found:
        if p.get('type') == 'page' and not p.get('url'):
            p['url'], p['how'] = '', '쪽이 답하지 않음'
            ask(p)
    return found


def pages():
    return [p for p in targets() if p.get('type') == 'page']


def wait_page(part):
    end = time.monotonic() + WAIT
    while True:
        try:
            found = pages()
            fit = [p for p in found if part in p['url'] and p.get('webSocketDebuggerUrl')]
            if fit:
                return next((p for p in fit if p.get('how') != 'hidden'), fit[0])
            why = '쪽이 답하지 않음: ' if any(not p['url'] for p in found) else '그 주소가 열려 있지 않음: '
        except (OSError, http.client.HTTPException, ValueError):
            why = '크롬이 답하지 않음: '
        if time.monotonic() >= end:
            sys.exit(why + part)
        time.sleep(1)


def evaluate(part, expression, press):
    page = wait_page(part)
    try:
        r = call(page['webSocketDebuggerUrl'], 'Runtime.evaluate', {
            'expression': expression, 'awaitPromise': True, 'returnByValue': True, 'userGesture': press}, 30)
    except TimeoutError:
        sys.exit('쪽이 답하지 않음: ' + part)
    except OSError as e:
        sys.exit(str(e))
    if 'exceptionDetails' in r:
        sys.exit('식이 실패: ' + json.dumps(r['exceptionDetails'], ensure_ascii=False)[:400])
    print(json.dumps(r.get('result', {}).get('value'), ensure_ascii=False))


def line(p):
    how = p.get('how')
    if how is None:
        return '%s %s' % (p.get('type'), p.get('url'))
    return '%s %s (%s)' % (p['type'], p['url'] or '빈 주소', '물어본 주소 · ' + how if p['url'] else how)


def main():
    a = sys.argv[1:]
    if a[0] == 'shot':
        shot(a[1])
    elif a[0] == 'task':
        task(a[1])
    elif a[0] == 'bar':
        bar()
    elif a[0] == 'find':
        find(a[1])
    elif a[0] == 'words':
        words()
    elif a[0] == 'word':
        words(a[1])
    elif a[0] == 'urls':
        print('\n'.join(p['url'] for p in pages()))
    elif a[0] == 'list':
        print('\n'.join(line(p) for p in targets()))
    elif a[0] == 'eval':
        evaluate(a[1], a[2], a[3:] == ['press'])


if __name__ == '__main__':
    main()
