"""게임마다 따로 된 주소를 만드는 도구.
index.html을 고친 뒤에 `python3 tools/solo.py`를 돌리면 /worm/ 같은 폴더가 새로 만들어짐.
게임을 추가하려면 L에 한 줄 추가하면 됨."""
import re, pathlib, html
R = pathlib.Path(__file__).resolve().parent.parent
URL = 'https://useai-lhg.github.io/'
# 폴더 이름, 게임 이름, 설명, 사이트 안에서의 주소
L = [('worm', '지렁이', '사과를 먹고 길어지는 게임', '#mini/worm'),
     ('block', '블록 쌓기', '한 줄을 채우면 사라지는 블록 게임', '#mini/block'),
     ('mine', '지뢰찾기', '지뢰를 피해 칸을 모두 여는 게임', '#mini/mine'),
     ('bullet', '탄막 피하기', '책이 쏘는 글자를 피하는 게임', '#mini/shot'),
     ('casino', '당첨민국 카지노', '첫 입장 무료', '#casino'),
     ('chicken', '화형대에서 닭을 튀겼더니, 왕이 줄을 섰다', '웹소설, 전 20화 완결', '#novel/1')]
src = (R / 'index.html').read_text(encoding='utf8')

def sub(t, a, b, n=1):
    assert t.count(a) == n, (a[:60], t.count(a))
    return t.replace(a, b)

for d, name, desc, go in L:
    t, u, e = src, URL + d + '/', html.escape
    kind = 'cz' if d == 'casino' else 'nv' if d == 'chicken' else 'mini'
    # 이름, 설명, 공유 그림
    t = sub(t, '<title>UseAI</title>', f'<base href="/"><title>{e(name)} - UseAI</title>')
    t = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(desc)}">', t)
    t = sub(t, '<link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="apple-touch-icon.png">', f'<link rel="icon" href="{d}/icon.png"><link rel="apple-touch-icon" href="{d}/icon.png">')
    t = sub(t, f'<link rel="canonical" href="{URL}">', f'<link rel="canonical" href="{u}">')
    t = sub(t, '<meta property="og:title" content="UseAI">', f'<meta property="og:title" content="{e(name)}">')
    t = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(desc)}">', t)
    t = sub(t, f'<meta property="og:url" content="{URL}">', f'<meta property="og:url" content="{u}">')
    t = sub(t, URL + 'og.jpg', u + 'og.jpg')
    # 이 게임의 주소만 여기서 열고, 나머지는 UseAI로 보냄
    ok = {'mini': f"h===''||h==='{go}'", 'cz': "h===''||h==='#casino'||h==='#edu'", 'nv': f"h===''||h==='{go}'||h.startsWith('{go}/')"}[kind]
    boot = f"""<script>
{{const ok=h=>{ok},P=location.pathname;if(!ok(location.hash))location.replace('/'+location.hash);
for(const k of['pushState','replaceState']){{const f=history[k].bind(history);history[k]=(a,b,c)=>f(a,b,c?.[0]==='#'?P+c:c)}}
addEventListener('hashchange',e=>{{if(!ok(location.hash)){{e.stopImmediatePropagation();location.replace('/'+location.hash)}}}});
addEventListener('click',e=>{{const h=e.target.closest?.('a[href^="#"]')?.getAttribute('href');if(!h||h==='#'||e.defaultPrevented||e.ctrlKey||e.metaKey||e.shiftKey||!ok(h))return;e.preventDefault();location.hash=h}})}}
</script>"""
    if kind == 'cz':
        boot = '<style>#home>*{display:none!important}#home>#glist{display:block!important;margin:0}#glist>*:not(.cz){display:none!important}#glist>.cz{min-height:100svh;margin:0!important}#glist .cz .tags{pointer-events:none}</style>' + boot
    else:
        boot = '<style>#home{display:none!important}</style>' + boot
    t = t.replace('</head>', boot + '</head>', 1)
    if kind != 'cz':
        t = sub(t, 'const state=()=>{const h=location.hash,', f"const state=()=>{{const h=location.hash||'{go}',")
    t = sub(t, 'location.origin+location.pathname+b.dataset.sh', f"location.origin+location.pathname+(b.dataset.sh==='{go}'?'':b.dataset.sh)")
    if kind == 'cz':  # 카지노에도 UseAI로 돌아가는 버튼
        t = sub(t, '<body>', '<body><a href="/#games" class="czb">‹ UseAI</a><style>.czb{position:absolute;z-index:4;left:50px;top:26px;min-height:44px;display:flex;align-items:center;color:#fff;font-weight:700;text-decoration:none;text-shadow:0 1px 3px #000,0 0 8px #5a0000}.edu .czb{display:none}</style>')
    # 첫 화면의 3D 책상은 여기선 필요 없음
    t, n = re.subn(r'<script type="module">.*?</script>', '', t, flags=re.S); assert n == 1
    if kind != 'cz': t = sub(t, '<script src="edu/edu.js" defer></script>', '')
    (R / d).mkdir(exist_ok=True); (R / d / 'index.html').write_text(t, encoding='utf8')
    print(d, len(t))
