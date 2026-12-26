# -*- coding: utf-8 -*-
"""강의실 시험(class_*.py) 공용 도우미.

- 시험할 파일 = 이 파일 한 칸 위(저장소 뿌리)의 class.html · class-admin.html · class-api.js · class-mock.js
- 화면 사진 · 로그 = %TEMP%\\his_class_check\\ (저장소에 안 남김)
- with Serve(): 저장소 뿌리를 http://127.0.0.1:8131 로 내보내고, 그동안 브라우저 임시 프로필을
  %TEMP%\\his_class_check\\_tmp\\ 에 모았다가 끝나면 서버를 끄고 그 폴더를 지운다.
- 실제 Supabase 로는 요청을 보내지 않는다(각 시험이 바깥 요청을 가로채 가짜 응답을 준다).
"""
import json, os, shutil, socket, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
# 환경 변수로 바꿀 수 있음(여러 세션이 같은 PC 에서 시험을 돌릴 때): HIS_CLASS_OUT = 출력 폴더 · HIS_CLASS_PORT = 포트
OUT = os.environ.get('HIS_CLASS_OUT') or os.path.join(tempfile.gettempdir(), 'his_class_check')
TMP = os.path.join(OUT, '_tmp')
PORT = int(os.environ.get('HIS_CLASS_PORT') or 8131)
ORIGIN = 'http://127.0.0.1:%d' % PORT
SAMPLES = os.path.join(HERE, 'class_runner_samples.json')  # 영상 설명 txt 다섯 개(수업 영상 만들기가 쓴 것)


def out(name):
    """출력 파일 경로(%TEMP%\\his_class_check\\name)."""
    os.makedirs(OUT, exist_ok=True)
    return os.path.join(OUT, name)


def samples():
    """{파일 이름: 내용} — 영상 설명 txt 다섯 개."""
    with open(SAMPLES, 'r', encoding='utf-8') as f:
        return json.load(f)


def sample_file(key):
    """이름에 key 가 든 txt 를 Playwright set_input_files 꼴로."""
    for name, text in samples().items():
        if key in name:
            return {'name': name, 'mimeType': 'text/plain', 'buffer': text.encode('utf-8')}
    raise KeyError(key)


def port_free(p=PORT):
    s = socket.socket()
    try:
        s.bind(('127.0.0.1', p))
        return True
    except OSError:
        return False
    finally:
        s.close()


class Serve(object):
    def __enter__(self):
        if not port_free(PORT):
            raise SystemExit('포트 %d 을 다른 프로그램이 쓰고 있어 멈춥니다' % PORT)
        os.makedirs(TMP, exist_ok=True)
        self.env = dict((k, os.environ.get(k)) for k in ('TEMP', 'TMP'))
        os.environ['TEMP'] = os.environ['TMP'] = TMP
        self.srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1', '--directory', REPO],
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(100):
            if not port_free(PORT):
                break
            time.sleep(0.1)
        return self

    def __exit__(self, *a):
        try:
            self.srv.terminate()
            try:
                self.srv.wait(5)
            except Exception:
                self.srv.kill()
        finally:
            for k, v in self.env.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
            shutil.rmtree(TMP, ignore_errors=True)
            if os.path.isdir(TMP):
                print('! 임시 프로필 폴더가 남음:', TMP)
        return False


# 11-18 썸네일(원장님 «썸네일로 넣어»): 두 앱이 영상 그림 https://i.ytimg.com/vi/<id>/<크기>.jpg 를 부름
#   → 시험에서는 진짜 유튜브로 안 나가고 가짜 그림으로 채움(«바깥 요청 0» 에는 안 셈 · 처리기마다 other 앞에서 yt_img(route) 한 줄)
#   영상 id 로 경우를 고름: GRAY… = 404 + 120×90 회색(없는 영상) · FAIL… = 받기 실패(abort) · NOMX… = maxresdefault 만 404 회색 · 그 밖 = 320×180 그림
YT_IMG = []   # 가짜 그림으로 채운 주소(시험이 셈)
_PNG = {}


def _png(w, h, rows):
    """rows = [(높이, (r, g, b)), …] 가로 띠 그림(PIL 없이 · 몇백 바이트)."""
    import struct, zlib
    raw = b''
    for hh, rgb in rows:
        raw += (b'\x00' + bytes(rgb) * w) * hh
    def ck(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + ck(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + ck(b'IDAT', zlib.compress(raw, 9)) + ck(b'IEND', b'')


def yt_img(route, seen=None):
    """i.ytimg.com 이면 가짜 그림으로 채우고 True(seen 이 있으면 거기에도 적음) · 아니면 False(부른 쪽이 하던 대로)."""
    url = route.request.url
    if not (url.startswith('https://i.ytimg.com/') or url.startswith('http://i.ytimg.com/')):
        return False
    YT_IMG.append(url)
    if seen is not None:
        seen.append(url)
    p = url.split('/vi/', 1)[-1].split('/')
    vid, size = p[0], (p[1] if len(p) > 1 else '').split('.')[0]
    if 'ok' not in _PNG:
        _PNG['ok'] = _png(320, 180, [(60, (11, 61, 46)), (60, (244, 238, 216)), (60, (201, 162, 39))])
        _PNG['gray'] = _png(120, 90, [(90, (204, 204, 204))])
    if vid.startswith('FAIL'):
        route.abort()
    elif vid.startswith('GRAY') or (vid.startswith('NOMX') and size == 'maxresdefault'):
        route.fulfill(status=404, headers={'content-type': 'image/png'}, body=_PNG['gray'])
    else:
        route.fulfill(status=200, headers={'content-type': 'image/png'}, body=_PNG['ok'])
    return True
