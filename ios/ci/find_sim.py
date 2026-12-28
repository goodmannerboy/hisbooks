# simctl list devices available -j → 준 이름 가운데 가장 새 iOS 의 시뮬레이터 번호(같은 iOS 면 앞 이름)
import json
import re
import sys

names, best = sys.argv[1:], None
for runtime, devices in json.load(sys.stdin)['devices'].items():
    m = re.search(r'iOS-(\d+)-(\d+)', runtime)
    for d in devices if m else []:
        if d['name'] in names:
            k = (int(m.group(1)), int(m.group(2)), -names.index(d['name']))
            if best is None or k > best[0]:
                best = (k, d['udid'], d['name'])
if best is None:
    sys.exit(1)
print(best[2], best[0][:2], file=sys.stderr)
print(best[1])
