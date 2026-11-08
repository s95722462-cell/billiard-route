# src/engine.js 를 src/page.html 에 넣어 index.html(공개용)을 만든다. 실행: python build.py
import os
H = os.path.dirname(os.path.abspath(__file__))
body = open(os.path.join(H, 'src', 'page.html'), encoding='utf-8').read().replace('/*ENGINE*/', open(os.path.join(H, 'src', 'engine.js'), encoding='utf-8').read())
HEAD = ('<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
        '<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0}img{max-width:100%}</style>\n</head>\n<body>\n')
open(os.path.join(H, 'index.html'), 'w', encoding='utf-8').write(HEAD + body + '\n</body>\n</html>\n')
print('index.html', len(body))
