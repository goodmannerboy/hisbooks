# class_wide_top.py <시험 파일> [그 시험의 인자…]
# 폰의 새 첫 화면(학습 폴더 · 창)이 아니라 태블릿 · PC 의 첫 화면 차례로 그 시험을 돌린다(window.NFNO = 1).
#   새 첫 화면이 생기기 전에 만든 시험들이 첫 화면의 옛 목록에서 안쪽 화면으로 들어가므로, 안쪽 화면을 볼 때 이렇게 돌린다.
#   새 첫 화면은 class_nf_e2e.py 가 본다.
import os, sys, runpy, subprocess
from playwright.sync_api import Browser
def wrap(name):
    f = getattr(Browser, name)
    def g(self, *a, **k):
        c = f(self, *a, **k); c.add_init_script('window.NFNO = 1;'); return c
    setattr(Browser, name, g)
wrap('new_context'); wrap('new_page')
ME = os.path.abspath(__file__); P0 = subprocess.Popen.__init__
def pinit(self, args, *a, **k):   # 갈래마다 제 파일을 다시 띄우는 시험도 같은 차례로
    if isinstance(args, (list, tuple)) and ME not in args:
        args = list(args); n = [i for i, x in enumerate(args) if str(x).endswith('_e2e.py')]
        if n: args.insert(n[0], ME)
    return P0(self, args, *a, **k)
subprocess.Popen.__init__ = pinit
f = os.path.abspath(sys.argv[1]); sys.argv = [f] + sys.argv[2:]; sys.path.insert(0, os.path.dirname(f)); runpy.run_path(f, run_name='__main__')
