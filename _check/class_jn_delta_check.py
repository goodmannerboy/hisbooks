# -*- coding: utf-8 -*-
"""JN1(성장일지 · 띠 · 알림 넓히기) 학생 앱 «안 바뀜» 검사 — 일지도 띠도 없는 학생의 화면이 바탕과 픽셀까지 같은지
Usage:
  py -3 _check/class_jn_delta_check.py [--base 5109569] [--out <그림 폴더>]

- 바탕 = git show <base>:<파일>(class*.js · class*.html · 그림 · vendor) 을 임시 폴더에 풀어 띄움(끝나면 지움)
- 사본 = 이 저장소 작업 폴더 그대로
- 8 장 = 폭 360 · 1280 × 영상 있는 학생(최새봄) · 영상 없는 학생(나빈칸 · 연습 자료에 반 하나 더함) × 빈 답(?demo=1&fake=1) · 옛 서버(&nojn=1)
- 장마다: 바탕 ↔ 사본 전체 그림 픽셀 차 0 · .nts · .jrc · .jrl · [class^=jr-] 0 · #jr-css 없음 · class-jr.js 안 받음 · 콘솔 오류 0 ·
  사본의 lec_feed_me 부름 = 빈 답 1 / 옛 서버 1 → #j 로 가도 더 안 부름(0)
- 시각 · 바깥 요청: 두 쪽 모두 같은 고정 시각(Date 만 · 타이머는 그대로) · 127.0.0.1 밖 요청은 막음(두 쪽 같음)
- 헤드리스 Chromium · 실행마다 새 임시 프로필(Playwright 기본) · WebKit 은 안 돌림
"""
import argparse, io, os, shutil, socket, subprocess, sys, tempfile, time, datetime
from urllib.parse import urlsplit

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
FLAGS = ['--no-first-run', '--disable-default-apps', '--disable-extensions', '--disable-component-update',
         '--disable-background-networking']
UA_AND = ('Mozilla/5.0 (Linux; Android 14; SM-S921N) AppleWebKit/537.36 (KHTML, like Gecko) '
          'Chrome/131.0.0.0 Mobile Safari/537.36')
WHO = {'main': '최새봄'}
FIXED = datetime.datetime(2026, 12, 8, 19, 20, 0)   # 화요일 저녁(서울) · 두 쪽 같음


PORTS = []


def free_port():
    n = int(os.environ.get('HIS_CLASS_PORT') or 0)   # 12-21 «한 집»: 여럿이 나눠 돌릴 때 쓸 포트 자리(그 수부터 빈 것 · 없으면 예전처럼 아무 포트)
    while n:
        with socket.socket() as t:
            if n not in PORTS and t.connect_ex(('127.0.0.1', n)):
                PORTS.append(n)
                return n
        n += 1
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


def extract_base(rev, dst):
    if os.path.isdir(rev):   # 12-28 안쪽 3D: 바탕이 폴더(앞 판 뿌리)면 그대로 복사
        copy_top(rev, dst)
        return len(os.listdir(dst))
    names = subprocess.check_output(['git', '-C', REPO, 'ls-tree', '-r', '--name-only', rev], text=True,
                                    encoding='utf-8').split('\n')
    keep = [n for n in names if n and '/' not in n and (n.startswith('class') or n.startswith('vendor-') or
                                                         n.endswith(('.png', '.svg', '.ico', '.webmanifest', '.json')))]
    keep += [n for n in names if n.startswith('class-k3/')]   # 12-29: 3D 그림 폴더도(copy_top 과 같게)
    for n in keep:
        b = subprocess.check_output(['git', '-C', REPO, 'show', '%s:%s' % (rev, n)])
        os.makedirs(os.path.dirname(os.path.join(dst, n)), exist_ok=True)
        io.open(os.path.join(dst, n), 'wb').write(b)
    return len(keep)


ONEHOUSE = ('/* ── D1 과제를 아는 카드', '/* ── E1 끝 ── */')


IN3 = ('/* 안쪽 3D(히즈클래스)', '/* 안쪽 3D 끝 */')


def in3_css(dst):
    """12-28 «안쪽 3D»: 새 판의 꾸밈 덩이를 바탕 사본의 같은 자리(로그인 3D 끝 뒤 · 없으면 머리의 마지막 style 뒤)에 넣음. 이미 있으면 그대로"""
    p = os.path.join(dst, 'class.html')
    b = io.open(p, encoding='utf-8', newline='').read()
    n = io.open(os.path.join(REPO, 'class.html'), encoding='utf-8', newline='').read()
    if IN3[0] in b or IN3[0] not in n:
        return False
    i, j = n.index(IN3[0]), n.index(IN3[1]) + len(IN3[1])
    a = '/* 로그인 3D 끝 */\n</style>\n'
    k = b.index(a) + len(a) if a in b else b.rindex('</style>', 0, b.index('</head>')) + len('</style>')
    b = b[:k] + '<style>\n' + n[i:j] + '\n</style>\n' + b[k:]
    io.open(p, 'w', encoding='utf-8', newline='').write(b)
    return True


def onehouse_css(dst):
    x = in3_css(dst)
    return _onehouse_css(dst) or x


def _onehouse_css(dst):
    """12-21 «한 집»: 새 판 class.html 의 D1 · E1 CSS 덩어리(모서리 · 단추 글 · 누름 · 틈)를 바탕 사본 class.html 의 같은 자리(VC1 끝 뒤)에 넣음.
    바탕 ↔ 새 판 «안 바뀜» 픽셀 견줌에서 일부러 바꾼 겉모양은 두 쪽 같게 하고, 그 밖(그리는 글 · 자리)이 같은지만 보게 함.
    바탕이 이미 한 집 판이면 그대로 둠. 돌려줌 = 넣었나"""
    p = os.path.join(dst, 'class.html')
    b = io.open(p, encoding='utf-8', newline='').read()
    if ONEHOUSE[0] in b:
        return False
    n = io.open(os.path.join(REPO, 'class.html'), encoding='utf-8', newline='').read()
    i, j = n.index(ONEHOUSE[0]), n.index(ONEHOUSE[1]) + len(ONEHOUSE[1])
    k = b.rindex('</style>', 0, b.index('</head>'))   # 새 판과 같은 자리 = 머리의 마지막 style 끝(VC1 앞 판도 됨)
    b = b[:k] + n[i:j] + ('\r\n' if '\r\n' in b else '\n') + b[k:]
    io.open(p, 'w', encoding='utf-8', newline='').write(b)
    return True


def copy_top(src, dst):
    """바탕 폴더(작업 사본)에서 extract_base 와 같은 파일 + assets 만 dst 로 복사"""
    for n in os.listdir(src):
        if os.path.isfile(os.path.join(src, n)) and (n.startswith('class') or n.startswith('vendor-') or n.endswith(('.png', '.svg', '.ico', '.webmanifest', '.json'))):
            shutil.copyfile(os.path.join(src, n), os.path.join(dst, n))
    for d in ('assets', 'class-k3'):   # 12-29: class-k3(3D 그림)가 빠져 바탕 쪽 카드만 그림 없이 찍히던 것
        if os.path.isdir(os.path.join(src, d)):
            shutil.copytree(os.path.join(src, d), os.path.join(dst, d), dirs_exist_ok=True)


def novid_src(root):
    """영상 없는 반 학생 «나빈칸»(c-none · 9090)을 더한 class-mock.js 글(두 쪽 같은 덧댐)"""
    s = io.open(os.path.join(root, 'class-mock.js'), encoding='utf-8').read()
    reps = [("class_ids: ['*'], lesson_on", "class_ids: ['c-g1a', 'c-g2b'], lesson_on"),
            ("4502, ['*'], 'Benjamin'", "4502, ['c-g1a', 'c-g2b'], 'Benjamin'")]
    a = "stu('s2003', '강노을', '4444')" + chr(10) + "      ] }"
    reps.append((a, a + "," + chr(10) + "      { id: 'c-none', name: '중1 C반', owner: 'Joey', students: [ stu('s3001', '나빈칸', '9090') ] }"))
    b = "agree(GA, 'agree', -4, 18, 58);"
    reps.append((b, b + chr(10) + "    agree('s3001|나빈칸', 'agree', -4, 18, 59);"))
    for x, y in reps:
        assert s.count(x) == 1, x[:60]
        s = s.replace(x, y)
    return s


FAKE_PWA = r'''(() => {
  const mm = window.matchMedia.bind(window);
  window.matchMedia = (q) => (/display-mode:\s*standalone/.test(String(q)) ? {matches: true, media: q, onchange: null, addListener() {}, removeListener() {}, addEventListener() {}, removeEventListener() {}, dispatchEvent() { return false; }} : mm(q));
  const N = function () {}; N.permission = '__PERM__'; N.requestPermission = () => Promise.resolve('__PERM__');
  try { Object.defineProperty(window, 'Notification', {value: N, configurable: true, writable: true}); } catch (e) {}
})();'''   # 2판: 홈 화면 앱 + 알림 되는 폰 흉내(검수 t5 와 같은 꼴)


def same_png(a, b):
    from PIL import Image, ImageChops
    ia, ib = Image.open(io.BytesIO(a)).convert('RGB'), Image.open(io.BytesIO(b)).convert('RGB')
    if ia.size != ib.size:
        return False, '크기 %s / %s' % (ia.size, ib.size)
    bb = ImageChops.difference(ia, ib).getbbox()
    return bb is None, ('다른 곳 %s' % (bb,)) if bb else ''


PROBE = '''() => ({
  nts: document.querySelectorAll('.nts').length, jrc: document.querySelectorAll('.jrc').length,
  jrl: document.querySelectorAll('.jrl').length, jrx: document.querySelectorAll('[class^="jr-"],[class*=" jr-"]').length,
  css: !!document.getElementById('jr-css'), jr: !!window.LecJr,
  calls: (window.LecMock && LecMock.callLog) ? LecMock.callLog().filter(function (x) { return x.fn === 'lec_feed_me'; }).length : -1
})'''


def shoot(br, base_url, w, who, q, mock_src, init=None):
    mob = w < 700
    kw = dict(viewport={'width': w, 'height': 780}, device_scale_factor=2 if mob else 1, has_touch=mob,
              locale='ko-KR', timezone_id='Asia/Seoul')
    if mob:
        kw['user_agent'] = UA_AND
        kw['is_mobile'] = True
    c = br.new_context(**kw)
    c.clock.set_fixed_time(FIXED)
    errs, reqs = [], []

    def rt(route):
        u = route.request.url
        hst = urlsplit(u).hostname
        if u.startswith(('data:', 'blob:')) or hst in (None, '127.0.0.1'):
            reqs.append(u)
            return route.continue_()
        return route.abort()
    c.route('**/*', rt)
    if mock_src is not None:
        c.route('**/class-mock.js*', lambda r: r.fulfill(status=200, body=mock_src, headers={
            'content-type': 'application/javascript; charset=utf-8', 'cache-control': 'no-store'}))
    if init:
        c.add_init_script(init)
    pg = c.new_page()
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))
    pg.on('console', lambda m: errs.append('console: ' + m.text[:200])
          if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pg.goto(base_url + 'class.html?' + q, wait_until='load')
    pg.wait_for_selector('#lgName', timeout=20000)
    if who == 'novid':
        pg.fill('#lgName', '나빈칸')
        pg.fill('#lgPin', '9090')
    else:
        pg.click('button.dchip[data-n="%s"]' % WHO[who])
    pg.wait_for_timeout(120)
    pg.click('#lgBtn')
    pg.wait_for_timeout(2200)
    b = pg.query_selector('[data-act="agree"], #consOk')
    if b and b.is_visible():
        b.click()
        pg.wait_for_timeout(1500)
    pg.wait_for_timeout(900)
    png = pg.screenshot(full_page=True, animations='disabled')
    pr = pg.evaluate(PROBE)
    return c, pg, png, pr, errs, reqs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', default='5109569')
    ap.add_argument('--out', default='')
    o = ap.parse_args()
    from playwright.sync_api import sync_playwright
    tmp = tempfile.mkdtemp(prefix='jn_delta_')
    ps = []
    bad = 0
    try:
        n = extract_base(o.base, tmp)
        in3_css(tmp)
        pa, pb = free_port(), free_port()
        for port, d in ((pa, REPO), (pb, tmp)):
            ps.append(subprocess.Popen([sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1', '-d', d],
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        time.sleep(1.2)
        print('바탕 %s 파일 %d개 · 사본 %s' % (o.base, n, REPO))
        mocks = {'after': novid_src(REPO), 'before': novid_src(tmp)}
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=FLAGS)
            try:
                for w in (360, 1280):
                    for who in ('main', 'novid'):
                        for qn, q in (('빈 답', 'demo=1&fake=1'), ('옛 서버', 'demo=1&fake=1&nojn=1')):
                            tag = '%d · %s · %s' % (w, '영상 있음' if who == 'main' else '영상 없음', qn)
                            res = {}
                            for tries in range(2):
                                res = {}
                                for side, url in (('before', 'http://127.0.0.1:%d/' % pb), ('after', 'http://127.0.0.1:%d/' % pa)):
                                    res[side] = shoot(br, url, w, who, q, mocks[side] if who == 'novid' else None)
                                same, why = same_png(res['before'][2], res['after'][2])
                                if same:
                                    break
                                if tries == 0:
                                    for side in res:
                                        res[side][0].close()
                            fails = []
                            if not same:
                                fails.append('그림 다름(' + why + ')')
                            pr = res['after'][3]
                            for k in ('nts', 'jrc', 'jrl', 'jrx'):
                                if pr[k]:
                                    fails.append('%s %d' % (k, pr[k]))
                            if pr['css'] or pr['jr']:
                                fails.append('리포트 글 실림')
                            if any('class-jr.js' in u for u in res['after'][5]):
                                fails.append('class-jr.js 받음')
                            for side in ('before', 'after'):
                                if res[side][4]:
                                    fails.append('%s 콘솔 %s' % (side, res[side][4][:3]))
                            c1 = pr['calls']
                            if c1 != 1:
                                fails.append('lec_feed_me 부름 %d(1이어야)' % c1)
                            c2 = None
                            if qn == '옛 서버':
                                pg = res['after'][1]
                                pg.evaluate("location.hash = '#j'")
                                pg.wait_for_timeout(1500)
                                pg.evaluate("history.back()")
                                pg.wait_for_timeout(1200)
                                c2 = pg.evaluate(PROBE)['calls'] - c1
                                if c2 != 0:
                                    fails.append('옛 서버 뒤 더 부름 %d' % c2)
                            if o.out:
                                nm = 'delta_%d_%s_%s' % (w, who, 'empty' if qn == '빈 답' else 'nojn')
                                io.open(os.path.join(o.out, nm + '.png'), 'wb').write(res['after'][2])
                            for side in res:
                                res[side][0].close()
                            print('%s %s · 부름 %d%s%s' % ('통과' if not fails else '실패', tag, c1,
                                                        '' if c2 is None else ' → 그 뒤 %d' % c2,
                                                        '' if not fails else ' · ' + ' / '.join(fails)))
                            bad += 1 if fails else 0
                # 2판: 홈 화면 앱 + 알림 되는 폰 흉내(push=on · news 거짓 = 연습 서버 기본) — 알림 단계 · 카드 · «켜는 법» 줄이 뜬 화면과 다시 연 화면도 바탕과 같은가
                for who in ('main', 'novid'):
                    for perm in ('default', 'denied'):
                        tag = '360 · %s · 알림 흉내 %s' % ('영상 있음' if who == 'main' else '영상 없음', perm)
                        fails = []
                        same = (False, '')
                        for tries in range(2):
                            pics = {}
                            for side, url in (('before', 'http://127.0.0.1:%d/' % pb), ('after', 'http://127.0.0.1:%d/' % pa)):
                                c, pg, png, pr, errs, reqs = shoot(br, url, 360, who, 'demo=1&fake=1&push=on',
                                                                   mocks[side] if who == 'novid' else None, init=FAKE_PWA.replace('__PERM__', perm))
                                pg.reload(wait_until='load')
                                pg.wait_for_timeout(3200)
                                pics[side] = (png, pg.screenshot(full_page=True, animations='disabled'), errs[:3],
                                              pg.evaluate("(document.querySelector('.alT') || {}).innerText || (document.querySelector('#alHow') || {}).innerText || ''"))
                                c.close()
                            s1, s2 = same_png(pics['before'][0], pics['after'][0]), same_png(pics['before'][1], pics['after'][1])
                            same = (s1[0] and s2[0], s1[1] + ' ' + s2[1])
                            if same[0]:
                                break
                        if not same[0]:
                            fails.append('그림 다름(' + same[1] + ')')
                        for side in ('before', 'after'):
                            if pics[side][2]:
                                fails.append('%s 콘솔 %s' % (side, pics[side][2]))
                        print('%s %s · 로그인 직후 · 다시 연 화면%s%s' % ('통과' if not fails else '실패', tag,
                                                                 (' · «%s»' % pics['after'][3].replace('\n', ' ')[:30]) if pics['after'][3] else '',
                                                                 '' if not fails else ' · ' + ' / '.join(fails)))
                        bad += 1 if fails else 0
            finally:
                br.close()
    finally:
        for p in ps:
            p.terminate()
        shutil.rmtree(tmp, ignore_errors=True)
    print('합계 8 장 + 알림 흉내 4 쌍(각 2장) · 실패 %d' % bad)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
