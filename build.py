# src/engine.js 를 src/page.html 에 넣어 index.html(공개용)을 만들고, src/system.html · src/shot.html 에 아래 칸을 붙여 system.html · shot.html 을 만든다. 실행: python build.py
import os
H = os.path.dirname(os.path.abspath(__file__))
rd = lambda *a: open(os.path.join(H, *a), encoding='utf-8').read()
def wr(name, text): open(os.path.join(H, name), 'w', encoding='utf-8', newline='').write(text); print(name, len(text))
# 두 쪽을 오가는 아래 칸 (앱에서는 앱이 따로 그리므로 여기서만 붙인다)
NAV = ('<style>.gnav{position:fixed;left:0;right:0;bottom:0;z-index:50;display:flex;justify-content:center;gap:8px;padding:8px 12px calc(8px + env(safe-area-inset-bottom,0px));'
       'background:rgba(14,18,16,.94);border-top:1px solid #26302b;backdrop-filter:blur(8px)}'
       '.gnav a{flex:0 1 200px;text-align:center;font:600 14px "IBM Plex Sans KR","Malgun Gothic",system-ui,sans-serif;color:#9aa59e;text-decoration:none;padding:6px 14px 7px;border-radius:14px;border:1px solid transparent;display:flex;flex-direction:column;align-items:center;gap:2px}'
       '.gnav svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}'
       '.gnav a[aria-current="page"]{color:#0e1210;background:#e9ede8}body{padding-bottom:88px!important}</style>\n'
       '<nav class="gnav" aria-label="화면"><a href="./"%s><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="6" cy="5" r="2.2"/><circle cx="18" cy="19" r="2.2"/><path d="M6 7.2V14a3 3 0 0 0 6 0V10a3 3 0 0 1 6 0v6.8"/></svg>길 찾기</a><a href="system.html"%s><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2.5" y="8" width="19" height="8" rx="1.5"/><path d="M6.5 8v3.2M10.2 8v3.2M13.8 8v3.2M17.5 8v3.2"/></svg>시스템</a><a href="shot.html"%s><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="2.6" fill="currentColor" stroke="none"/></svg>샷 연습</a></nav>\n')
CUR = ' aria-current="page"'
# 홈 화면 바로가기 그림(앱 아이콘)과 설치 정보 — 그림은 make_icon.py 가 만든다
ICON = ('<link rel="icon" type="image/png" href="favicon.png">\n<link rel="apple-touch-icon" href="apple-touch-icon.png">\n<link rel="manifest" href="manifest.webmanifest">\n'
        '<meta name="theme-color" content="#0c0f0e">\n<meta name="apple-mobile-web-app-capable" content="yes">\n<meta name="mobile-web-app-capable" content="yes">\n'
        '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">\n<meta name="apple-mobile-web-app-title" content="3쿠션 내비">\n')
# 맨 아래 안내: 연습용 도구라는 점과 3D 라이브러리 라이선스 (MIT 는 저작권 표시와 허가문을 같이 실어야 한다)
import html, re
INFO = ('<style>.ginfo{max-width:1000px;margin:26px auto 8px;padding:0 16px;font:400 12px/1.6 "IBM Plex Sans KR","Malgun Gothic",system-ui,sans-serif;color:#77827b}'
        '.ginfo p{margin:0 0 6px}.ginfo summary{cursor:pointer;color:#8b968f}.ginfo pre{white-space:pre-wrap;font:400 11px/1.5 ui-monospace,Consolas,monospace;color:#77827b;margin:8px 0 0}</style>\n'
        '<footer class="ginfo"><p>연습용 참고 도구입니다. 공의 움직임은 이론 계산이라 실제 당구대 · 공 · 천 상태에 따라 다를 수 있습니다. 개인 정보를 모으거나 보내지 않습니다.</p>'
        '<p>© GEN SYSTEM</p><details><summary>오픈 소스 라이선스</summary><pre>3D 보기: three.js 0.160.0\n\n' + html.escape(rd('src', 'three.LICENSE.txt')) + '</pre></details></footer>\n')
def info(text): assert text.count('</body>') == 1; return text.replace('</body>', INFO + '</body>')
# 앱에서는 글꼴을 인터넷에서 받지 않는다(인터넷 권한 없음) → 기기 글꼴로 보인다
def nofont(text): return re.sub(r'<link[^>]*fonts\.(googleapis|gstatic)\.com[^>]*>\n?', '', text)
def web(text): assert text.count('</head>') == 1; return text.replace('</head>', ICON + '</head>')
HEAD = ('<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
        '<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0}img{max-width:100%}</style>\n</head>\n<body>\n')
wr('index.html', web(HEAD.replace('<meta charset="utf-8">\n', '<meta charset="utf-8">\n<title>3쿠션 내비</title>\n')) + rd('src', 'page.html').replace('/*ENGINE*/', rd('src', 'engine.js')) + '\n' + INFO + NAV % (CUR, '', '') + '</body>\n</html>\n')
sysm = info(rd('src', 'system.html'))
wr('system.html', web(sysm).replace('</body>', NAV % ('', CUR, '') + '</body>'))
shot = info(rd('src', 'shot.html'))
wr('shot.html', web(shot).replace('</body>', NAV % ('', '', CUR) + '</body>'))

# 3D 라이브러리 (three.js 0.160.0, MIT — src/three.LICENSE.txt)
import shutil
shutil.copyfile(os.path.join(H, 'src', 'three.min.js'), os.path.join(H, 'three.min.js'))
# 앱(안드로이드)용: 아래 칸 없이 그대로. 앱 폴더가 있으면 같이 내보낸다 → 원본은 여기 src 하나
APP = r'D:\billiard_route_app\assets'
if os.path.isdir(APP):
    for name, text in (('index.html', HEAD + rd('src', 'page.html').replace('/*ENGINE*/', rd('src', 'engine.js')) + '\n' + INFO + '</body>\n</html>\n'), ('calc.html', sysm), ('shot.html', shot)):
        text = nofont(text); assert 'googleapis' not in text; open(os.path.join(APP, name), 'w', encoding='utf-8', newline='').write(text); print('app', name, len(text))
    shutil.copyfile(os.path.join(H, 'src', 'three.min.js'), os.path.join(APP, 'three.min.js'))

import json
wr('manifest.webmanifest', json.dumps({"name": "3쿠션 내비", "short_name": "3쿠션 내비", "start_url": "./", "scope": "./", "display": "standalone", "orientation": "any", "background_color": "#0c0f0e", "theme_color": "#0c0f0e", "lang": "ko",
    "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"}, {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"}]}, ensure_ascii=False, indent=1))
