# -*- coding: utf-8 -*-
"""폰의 새 첫 화면(§8-348) 시험 — 연습 서버 class-mock.js 만 · 운영 DB 0
python -X utf8 _check/class_nf_e2e.py [--wk] [행동 | 보호자 | 알림 | 제목 | 이름 …]   (--wk = 사파리 엔진 · 갈래를 안 적으면 모두 · 1~2분)"""
import os, sys, time
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import class_li_e2e as li
F = '&fake=1&jn=1&hk=1&lis=1&omr=1&vo=1'; ok = bad = 0; T0 = time.time(); er = []
ONLY = [a for a in sys.argv[1:] if not a.startswith('-')]
def part(n): return not ONLY or n in ONLY
def ck(n, v, x=''):
    global ok, bad
    if v: ok += 1
    else: bad += 1; print('✗', n, str(x)[:400])
ST="()=>({h:location.hash,sh:!!document.querySelector('.nf-sh'),shv:[...document.querySelectorAll('.nf-sh')].some(e=>e.getBoundingClientRect().height>0),lock:document.documentElement.classList.contains('nfl'),nf:!!document.querySelector('.wrap.nf'),nfh:document.documentElement.classList.contains('nfh'),y:Math.round(scrollY),t:(document.querySelector('.nf-sh h2,.nf-sh [role=dialog]')||{}).innerText||'',col:document.querySelector('meta[name=theme-color]').content,fy:document.activeElement&&document.activeElement.className})"
OV = "()=>({ov:document.documentElement.scrollWidth-innerWidth,ord:[...document.querySelector('.wrap').children].filter(e=>e.getBoundingClientRect().height>0).map(e=>(e.className||e.tagName).slice(0,22))})"
with li.Run() as R:
    if '--wk' in sys.argv: R.br.close(); R.br = R.pw.webkit.launch()
    def page(init='', w=390, h=797, mod=''):
        c, p = R.page(w=w, h=h, q=F, dsf=1); p.on('pageerror', lambda e: er.append(str(e)[:200])); p.set_default_timeout(8000)
        if init: p.add_init_script(init)
        if mod:   # 서버 답의 일지만 바꿈
            p.goto(R.url + p._q); p.wait_for_function('()=>window.Lec&&Lec.feedMe')
            p.evaluate("()=>{const f=Lec.feedMe;Lec.feedMe=function(){return f.apply(this,arguments).then(r=>{if(r&&r.j)r.j.forEach(x=>{%s});return r})}}" % mod)
            p.fill('#lgName', '김하늘'); p.fill('#lgPin', '1234'); p.click('#lgBtn'); p.wait_for_timeout(900)
            b = p.locator('button:visible', has_text='동의')
            if b.count() and not p.locator('.nf-c').count(): b.first.click()
        else: R.login(p)
        p.wait_for_selector('.nf-c'); p.wait_for_timeout(1200); return c, p
    if part('행동'):
        c,p=R.page(w=390,h=760,q=F,dsf=1); p.on('pageerror',lambda e:er.append(str(e)[:300]))
        p.set_default_timeout(5000); R.login(p); p.wait_for_selector('.nf-c'); S=lambda:p.evaluate(ST); W=p.wait_for_timeout
        s=S(); ck('첫 화면',s['nf'] and not s['sh'] and s['nfh'],s)
        # 시험 표시 → 범위 → 목록
        p.click('.nf-ex'); W(500); s=S(); ck('D-day → 범위 화면',s['h']=='#rng' and p.locator('.rxm').count()==1 and not s['nfh'],s)
        p.go_back(); W(500); s=S(); ck('범위에서 뒤로 → 첫 화면',s['nf'] and s['nfh'] and not s['sh'],s)
        # 판마다 열고 · 닫기 셋(닫기 단추 · 바깥 · 뒤로)
        for k in ('voc','gu','gram','lis','doc'):
            p.evaluate('()=>scrollTo(0,60)'); y=S()['y']
            for how in ('x','out','back'):
                p.click('.nf-fd[data-g=%s]'%k); W(330); s=S(); ck(k+' 열림',s['sh'] and s['lock'] and s['h']=='#f='+k,s)
                if how=='x': p.click('.nf-pn button[data-act=nfx]')
                elif how=='out': p.mouse.click(195,24)
                else: p.go_back()
                W(420); s=S(); ck(k+' 닫힘('+how+')',not s['shv'] and not s['lock'] and s['nf'] and s['h'] in ('','#') and s['y']==y,(y,s))
        # 빨리 두 번 · 닫자마자 다시
        p.click('.nf-fd[data-g=voc]'); W(330); p.go_back(); W(60); p.locator('.nf-fd[data-g=gram]').dispatch_event('click'); W(700); s=S(); ck('닫자마자 다른 폴더',s['sh'] and s['h']=='#f=gram',s); p.go_back(); W(420)
        # 수업 영상 모두 보기 → 영상 → 뒤로
        p.click('[data-act=nfo][data-g=vid]'); W(400); s=S(); ck('영상 판',s['sh'] and s['h']=='#f=vid',s)
        p.locator('.nf-sh .row:visible').first.click(); W(900); s=S(); ck('영상 화면',s['h'].startswith('#v=') and not s['lock'] and not s['nfh'],s)
        p.go_back(); W(700); s=S(); ck('영상에서 뒤로 → 영상 판',s['sh'] and s['h']=='#f=vid' and s['lock'],s)
        p.go_back(); W(420); s=S(); ck('한 번 더 뒤로 → 첫 화면',s['nf'] and not s['shv'],s)
        # 어휘 세트 → 뒤로
        p.click('.nf-fd[data-g=voc]'); W(330); r=p.locator('.nf-sh [data-act=s1open]:visible').first; r.click(); W(900); s=S(); ck('세트 화면',not s['nf'] or not s['sh'],s); hh=s['h']
        p.go_back(); W(700); s=S(); ck('세트에서 뒤로 → 어휘 폴더',s['sh'] and s['h']=='#f=voc',(hh,s)); p.go_back(); W(420)
        # 새로고침 때 열린 판
        p.click('.nf-fd[data-g=lis]'); W(330); p.reload(); W(1800); s=S(); ck('새로고침 = 안 깨짐',s['nf'],s)
        if s['sh']: p.go_back(); W(420); ck('새로고침 뒤 뒤로',not S()['shv'],S())
        # 영상 이어 보기 · OMR 단추 · 이름 · 소식 · 대화
        if not S()['nf']: p.goto(R.url+p._q); W(1500)
        p.click('.nf-va'); W(900); s=S(); ck('이어 보기 → 영상',s['h'].startswith('#v='),s); p.go_back(); W(600)
        for q,n in (('.nf-go','OMR 시작'),('.nf-top .nwb','소식'),('.nf-top .vo-hb','대화'),('.nf-top .av','이름'),('.nf-j .jrc-tb,.nf-j','일지')):
            a=p.evaluate("()=>location.hash+'|'+document.body.innerText.length+'|'+document.documentElement.className"); p.locator(q).first.click(position={'x':20,'y':18} if '일지' in n else None); W(900)
            b=p.evaluate("()=>location.hash+'|'+document.body.innerText.length+'|'+document.documentElement.className"); ck(n+' 눌림',a!=b,(a,b))
            p.goto(R.url+p._q); W(1300); ck(n+' 뒤 첫 화면',S()['nf'],S())
        # 폭 719 ↔ 720
        p.click('.nf-fd[data-g=gu]'); W(330); p.set_viewport_size({'width':800,'height':900}); W(900); s=S(); ck('800 = 예전 화면',not s['nf'] and not s['lock'] and not s['nfh'],s)
        p.set_viewport_size({'width':390,'height':760}); W(900); s=S(); ck('390 = 새 화면',s['nf'] and s['nfh'],s)
        ck('이름 글자 칸',p.evaluate("()=>!!localStorage.getItem('lec-nfl0')"))
        c.close()
    if part('보호자'):
        for w in (390, 320):
            c, p = page("localStorage.setItem('lec-who0', JSON.stringify('p'))", w=w); r = p.evaluate(OV); ck('보호자 폰 %d 넘침 없음 · 한 주 카드' % w, r['ov'] <= 0 and p.locator('.fam').count() == 1, r)
            a = p.evaluate("()=>{const f=document.querySelector('.fam').getBoundingClientRect(),j=document.querySelector('.nf-j').getBoundingClientRect();return f.top-j.bottom}"); ck('보호자 카드 사이 11', abs(a - 11) < 1.5, a)
            if w == 390: p.locator('.fam-b').first.click(); p.wait_for_timeout(500); ck('한마디 누름', p.locator('.fam-b[aria-pressed=true]').count() == 1)
            c.close()
    if part('알림'):
        c, p = page(); v = p.evaluate("()=>{const a=document.querySelector('.nf-va');return a.getAttribute('href')||a.closest('[href]').getAttribute('href')}"); u = R.url + p._q
        p.goto('about:blank'); p.goto(u + v); p.wait_for_timeout(1500); ck('알림 주소로 영상 바로 열림', p.evaluate('()=>location.hash') == v and p.locator('.nf-c').count() == 0)
        for h in ('#f=voc', '#f=doc', '#f=vid', '#rng', '#say', '#f=zzz', '#set'):
            p.goto('about:blank'); p.goto(u + h); p.wait_for_timeout(1200); a = p.evaluate("()=>({h:location.hash,n:document.getElementById('app').innerText.length})"); ck('바로 열기 ' + h, a['n'] > 30, a)
        c.close()
    if part('제목'):
        for nm, mod in (('긴 이름', "if(x.body)x.body.studentTitle='남궁빛나라의 성장일지'"), ('제목만', "if(x.body)x.body.studentTitle='성장일지'"), ('일지 없음', "x.kind='m';x.dk='2026-12'")):
            for w in (390, 320): c, p = page(w=w, mod=mod); r = p.evaluate(OV); ck('%s %d 넘침 없음' % (nm, w), r['ov'] <= 0, r); c.close()
    if part('이름'):
        c, p = page(); a = p.evaluate("()=>[...document.querySelectorAll('.wrap.nf button,.wrap.nf a')].filter(e=>e.getBoundingClientRect().height>0).map(e=>{const r=e.getBoundingClientRect();return [(e.getAttribute('aria-label')||e.innerText||'').trim().slice(0,40),Math.round(r.width),Math.round(r.height)]})")
        ck('누르는 곳마다 읽어 줄 이름', len(a) > 8 and all(x[0] for x in a), a); c.close()
ck('화면 오류 없음', not er, er)
print('통과', ok, '· 실패', bad, '· 초', round(time.time() - T0)); sys.exit(1 if bad else 0)
