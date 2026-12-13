# src/engine.js 를 src/page.html 에 넣어 index.html(공개용)을 만들고, src/system.html · src/shot.html 에 아래 칸을 붙여 system.html · shot.html 을 만든다. 실행: python build.py
import os
H = os.path.dirname(os.path.abspath(__file__))
rd = lambda *a: open(os.path.join(H, *a), encoding='utf-8').read()
def wr(name, text): open(os.path.join(H, name), 'w', encoding='utf-8', newline='').write(text); print(name, len(text))
# 두 쪽을 오가는 아래 칸 (앱에서는 앱이 따로 그리므로 여기서만 붙인다)
NAV = ('<style>.gnav{position:fixed;left:0;right:0;bottom:0;z-index:50;display:flex;justify-content:center;gap:8px;padding:8px 12px calc(8px + env(safe-area-inset-bottom,0px));'
       'background:rgba(14,18,16,.94);border-top:1px solid #26302b;backdrop-filter:blur(8px)}'
       '.gnav a{flex:0 1 200px;text-align:center;font:600 14px "IBM Plex Sans KR","Malgun Gothic",system-ui,sans-serif;color:#9aa59e;text-decoration:none;padding:10px 14px;border-radius:999px;border:1px solid transparent}'
       '.gnav a[aria-current="page"]{color:#0e1210;background:#e9ede8}body{padding-bottom:76px!important}</style>\n'
       '<nav class="gnav" aria-label="화면"><a href="./"%s>길 찾기</a><a href="system.html"%s>시스템</a><a href="shot.html"%s>샷 연습</a></nav>\n')
CUR = ' aria-current="page"'
HEAD = ('<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
        '<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0}img{max-width:100%}</style>\n</head>\n<body>\n')
wr('index.html', HEAD + rd('src', 'page.html').replace('/*ENGINE*/', rd('src', 'engine.js')) + '\n' + NAV % (CUR, '', '') + '</body>\n</html>\n')
sysm = rd('src', 'system.html'); assert sysm.count('</body>') == 1
wr('system.html', sysm.replace('</body>', NAV % ('', CUR, '') + '</body>'))
shot = rd('src', 'shot.html'); assert shot.count('</body>') == 1
wr('shot.html', shot.replace('</body>', NAV % ('', '', CUR) + '</body>'))

# 3D 라이브러리 (three.js 0.160.0, MIT — src/three.LICENSE.txt)
import shutil
shutil.copyfile(os.path.join(H, 'src', 'three.min.js'), os.path.join(H, 'three.min.js'))
# 앱(안드로이드)용: 아래 칸 없이 그대로. 앱 폴더가 있으면 같이 내보낸다 → 원본은 여기 src 하나
APP = r'D:\billiard_route_app\assets'
if os.path.isdir(APP):
    for name, text in (('index.html', HEAD + rd('src', 'page.html').replace('/*ENGINE*/', rd('src', 'engine.js')) + '\n</body>\n</html>\n'), ('calc.html', sysm), ('shot.html', shot)):
        open(os.path.join(APP, name), 'w', encoding='utf-8', newline='').write(text); print('app', name, len(text))
    shutil.copyfile(os.path.join(H, 'src', 'three.min.js'), os.path.join(APP, 'three.min.js'))
