# simctl list devices available -j → 준 이름 가운데 가장 새 iOS 의 시뮬레이터 번호(같은 iOS 면 앞 이름). IOS=18 처럼 주면 그 iOS 안에서만
import json
import os
import re
import sys

names, best, only = sys.argv[1:], None, os.environ.get('IOS', '')
for runtime, devices in json.load(sys.stdin)['devices'].items():
    m = re.search(r'iOS-(\d+)-(\d+)', runtime)
    if m and only and m.group(1) != only:
        continue
    for d in devices if m else []:
        if d['name'] in names:
            k = (int(m.group(1)), int(m.group(2)), -names.index(d['name']))
            if best is None or k > best[0]:
                best = (k, d['udid'], d['name'])
if best is None:
    sys.exit(1)
print(best[2], best[0][:2], file=sys.stderr)
print(best[1])
