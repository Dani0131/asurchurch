"""홈페이지를 만듭니다.

python build/build.py --out _site            공개용
python build/build.py --out 폴더 --preview   시안용 (맨 위 띠와 빨간 '필요' 표시가 보임)
"""
import argparse, json, os, re, shutil, sys
ap = argparse.ArgumentParser()
ap.add_argument('--out', required=True)
ap.add_argument('--preview', action='store_true')
ap.add_argument('--url', default='', help='공개 주소. 카카오톡 등에 공유할 때 나오는 사진에 씁니다')
args = ap.parse_args()
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
here, out = os.path.dirname(os.path.abspath(__file__)), args.out
os.makedirs(os.path.join(out, 'images'), exist_ok=True)
rd = lambda p, m='r': open(os.path.join(here, p), m, **({} if 'b' in m else {'encoding': 'utf8'})).read()
def wr(name, s):
    with open(os.path.join(out, name), 'w', encoding='utf8', newline='\n') as f: f.write(s)

# ── 지도 ──
import mapsvg
from creed import CREED
from content import AMPM, BASIC, END, ROOT, SPOKEN, TIME, WHEN, Photos, attrs, esc, inline, link, news, prose, read, rows, saved
for folder in ('static', 'data/sermons'):
    for f in (ROOT / folder).iterdir():
        shutil.copyfile(f, os.path.join(out, 'images', f.name))
photo = Photos(out)
WORSHIP, VISIT, PASTOR, ABOUT, WAYS, PICS = (read(n) for n in ('worship', 'visit', 'pastor', 'about', 'location', 'photos'))
from mapsvg import draw, label, path, WALK
ROUTE = f'<path class="route" d="{path(WALK[:1] + WALK[2:])}"/>' * 2
STATION = '<g class="sta" transform="translate(300 372)"><rect x="-46" y="-19" width="92" height="38" rx="19"/><text dy=".36em">양재역</text></g>'
NAMES = label('강남대로', 40, -255, 'road') + label('강남대로', 196, 175, 'road') + label('남부순환로', -30, 402, 'road') + label('남부순환로', 640, 300, 'road') + label('효령로', -330, -140, 'road') + label('강남대로43길', -120, 30) + label('서운로', -250, 40)
svgmap = lambda w, h, x='': f'<svg viewBox="-1200 -700 2400 1400" aria-hidden="true">{draw(w, h)}{x}{STATION if x else ""}{NAMES}</svg>'
LG = json.loads(rd('logo.json'))
from urllib.parse import quote
svg = lambda i: f'<svg aria-hidden="true"><use href="#{i}"/></svg>'
def fill(t):
    for k, v in {'@@LE@@': '<span class="u en">' + svg('l'), '@@L@@': '<span class="u">' + svg('l'), '@@R@@': svg('r') + '</span>'}.items(): t = t.replace(k, v)
    return t

src = rd('template.html').replace('주일 오전 11시 30분', f'주일 {SPOKEN}').replace('주일 오전 11:30', WHEN).replace('<em>11:30</em>', f'<em>{TIME}</em>')
css = re.search(r'<style>\n(.*?)</style>', src, re.S).group(1)
css = re.sub(r'^  ', '', css, flags=re.M)
def sub(a, b, n=1):
    global css
    assert css.count(a) == n, (a, css.count(a)); css = css.replace(a, b)
sub('--serif: "Source Serif 4", "Noto Serif KR", Batang, serif;', '--sans: "Gyeonggi Title", "Malgun Gothic", sans-serif;\n  --serif: "Instrument Serif", "Gyeonggi Batang", Batang, serif;')
sub('400 18px/1.7 "Pretendard Variable", Pretendard, "Malgun Gothic", "Apple SD Gothic Neo", sans-serif', '300 18px/1.7 var(--sans)')
css = css.replace('font-weight: 900', 'font-weight: 800')
sub('url("@@LOGO@@")', 'url("data:image/svg+xml,' + quote(LG['logo']) + '")')
sub('--green: #35c275;     /* 강조 면, 버튼 */', '--green: #35c275;     /* 강조 면, 버튼 */\n  --sky: #35c275;       /* 맨 아래 안내 띠 */')
sub('aspect-ratio: 1000 / 424', 'aspect-ratio: 745 / 308')
sub('stroke: #7cc59c', 'stroke: #8fb8a2')
css += '''
.bar .tools { display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 4px 20px; }
.bar select { min-height: 28px; padding: 2px 6px; border: 1px solid var(--deep); border-radius: 6px; background: #fff; color: inherit; font: inherit; }
.links a[aria-current] { box-shadow: inset 0 -4px var(--leaf); }

/* 영어 명조는 가늘어서 조금 키운다 */
.u.en em { font-size: 1.12em; line-height: 1; font-weight: 400; }
.clock .u.en em { font-size: 1.1em; }

/* 사진과 첫 화면 영상 */
.slot img, .photo img { display: block; width: 100%; height: 100%; object-fit: cover; }
.slot:has(img) { grid-template: 100% / 100%; padding: 0; overflow: hidden; }
.photo { border-radius: 14px; overflow: hidden; }
.photo.wide { aspect-ratio: 16 / 8; }
.photo.side { margin-top: 36px; aspect-ratio: 4 / 3; }
.hero video { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.hero::after { background: rgb(0 32 17 / .64); }
.hero .stop { position: absolute; right: 16px; bottom: 16px; z-index: 2; min-height: 44px; padding: 8px 16px; border: 0; border-radius: 10px; background: rgb(0 32 17 / .7); color: #fff; font: 700 15px var(--sans); cursor: pointer; }
.hero .stop:hover { background: #fff; color: var(--deep); }

.clip { display: block; text-decoration: none; }
.clip .pic { position: relative; display: block; aspect-ratio: 16 / 9; border-radius: 14px; overflow: hidden; }
.clip .pic::after { content: "▶"; position: absolute; right: 12px; bottom: 12px; display: grid; place-items: center; width: 48px; height: 48px; padding-left: 4px; border-radius: 50%; background: var(--green); color: var(--deep); font-size: 17px; line-height: 1; }
.clip img { width: 100%; height: 100%; object-fit: cover; transition: transform .3s; }
.clip:hover img { transform: scale(1.03); }
.clip strong { display: block; margin-top: 14px; font-size: clamp(20px, 1.8vw, 25px); font-weight: 800; letter-spacing: -0.02em; line-height: 1.4; }
.clip > span:last-child { color: var(--sub); }

/* 비전 */
.vision { background: var(--green); padding-block: var(--space); }
.vision .say { margin-top: 28px; max-width: 26em; font-size: clamp(20px, 2.2vw, 30px); font-weight: 700; line-height: 1.55; letter-spacing: -0.02em; }
.vision + .walk { margin-top: -4.5vw; }
.walk { padding-top: calc(var(--space) + 4.5vw); background: #002111; clip-path: polygon(0 4.5vw, 100% 0, 100% 100%, 0 100%); text-align: center; }
.walk h2, .walk .end { padding-inline: 24px; }
.walk ol { margin-top: clamp(28px, 4vw, 56px); }
.walk li { display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: clamp(560px, 56vw, 860px); padding: 72px 24px; background: center / cover no-repeat; }
.walk small { display: grid; place-items: center; width: 64px; height: 38px; margin-bottom: clamp(32px, 4vw, 60px); border: 2px solid var(--green); border-radius: 50%; background: #fff; color: #014124; font-size: 24px; line-height: 1; }
.walk h3 { font-size: clamp(68px, 8vw, 112px); line-height: 1; }
.walk h3 svg { display: block; height: 1em; fill: #fff; }
.walk h4 { margin-top: clamp(24px, 2.6vw, 38px); font-size: clamp(25px, 2.5vw, 34px); font-weight: 800; letter-spacing: -0.02em; line-height: 1.35; }
.walk p { margin-top: 18px; color: #c3cbc7; font-size: clamp(17px, 1.5vw, 21px); line-height: 1.8; word-break: keep-all; }
.walk p.note { font-size: clamp(15px, 1.1vw, 16px); line-height: 1.7; }
.walk p + h4 { margin-top: clamp(40px, 4vw, 60px); }
.walk .end { margin: 0; padding-block: 0 var(--space); color: #fff; font-weight: 600; }
@media (max-width: 860px) { .walk li { min-height: 0; padding-block: 88px; } .walk li p { max-width: 24em; } .walk li br { display: none; } }
.circle { padding: 32px var(--gap); color: #014124; }
.stage { container-type: inline-size; position: relative; width: min(100%, 1120px, calc((100svh - 140px) * 1.707)); min-width: 780px; aspect-ratio: 1024 / 600; margin-inline: auto; --u: calc(100cqi / 1024); }
.stage .ring { position: absolute; inset: 0; width: 100%; height: 100%; }
.stage h2 { position: absolute; right: calc(24 * var(--u)); top: 0; font-size: calc(33 * var(--u)); font-weight: 800; letter-spacing: -.02em; line-height: 1.25; }
.stage .eng { position: absolute; left: calc(28 * var(--u)); top: 0; font-size: calc(38 * var(--u)); line-height: 1.1; }
.stage .eng b { display: block; font-weight: 800; letter-spacing: -.02em; }
.stage .eng svg { width: calc(182 * var(--u)); margin-top: calc(6 * var(--u)); fill: currentColor; }
.stage li { position: absolute; left: calc(var(--x) * var(--u)); top: calc(var(--y) * var(--u)); }
.stage li svg { fill: currentColor; }
.stage .no { height: calc(21 * var(--u)); }
.stage .as { width: calc(26 * var(--w) * var(--u)); margin: calc(8 * var(--u)) 0 calc(5 * var(--u)); }
.stage li span { font-size: calc(18 * var(--u)); font-weight: 700; line-height: 1.3; white-space: nowrap; }
.spots { display: none; }
@media (max-width: 900px) {
  .circle { padding-block: var(--space); }
  .stage { display: flex; flex-direction: column; width: 100%; min-width: 0; aspect-ratio: auto; }
  .stage .eng, .stage h2, .stage .ring, .stage li { position: static; }
  .stage .eng { order: -1; font-size: 22px; }
  .stage .eng svg { width: 116px; margin-top: 4px; }
  .stage h2 { margin-top: 14px; font-size: clamp(30px, 7vw, 44px); }
  .stage h2 br { display: none; }
  .stage .ring { height: auto; margin-block: 12px 20px; }
  .stage .ring [stroke] { vector-effect: non-scaling-stroke; stroke-width: 1.4; }
  .stage .ring [stroke-dasharray] { stroke-width: .8; }
  .spots { display: block; }
  .spots circle { fill: var(--green); }
  .spots text { fill: #014124; stroke: none; font-size: 44px; font-weight: 700; }
  .stage li { display: grid; grid-template-columns: 34px 124px 1fr; align-items: center; padding-block: 14px; border-top: 1px solid #b9c8bf; }
  .stage li:last-child { border-bottom: 1px solid #b9c8bf; }
  .stage .no { height: 24px; }
  .stage .as { width: calc(28px * var(--w)); margin: 0; }
  .stage li span { font-size: 18px; }
}
.pastor .slot img { object-position: 50% 27%; }
.greeting .slot img { object-position: 50% 60%; }
.vision { padding-bottom: calc(var(--space) + 4.5vw); }
.vision blockquote { margin-top: 32px; font-size: clamp(18px, 1.5vw, 20px); }

/* 홈: 네 걸음, 소식 */
.steps.brief ol { display: grid; grid-template-columns: repeat(4, 1fr); gap: 32px clamp(18px, 2.4vw, 36px); }
.steps.brief li, .steps.brief li:last-child { display: block; padding: 20px 0 0; border: 0; border-top: 4px solid var(--green); }
.steps.brief li b { margin: 6px 0 10px; font-size: clamp(27px, 2.7vw, 38px); }
.steps.brief li > span { font-size: clamp(18px, 1.5vw, 20px); font-weight: 600; }
.news { padding-block: var(--space); }
.news li { display: grid; grid-template-columns: 5fr 7fr; gap: 24px clamp(28px, 4vw, 64px); align-items: center; padding-block: 28px; border-bottom: 1px solid #b9c8bf; }
.news ul { margin-top: 12px; }
.news .photo { aspect-ratio: 16 / 9; }
.news small { font-size: 16px; font-weight: 700; color: var(--leaf); }
.news h3 { margin: 4px 0 8px; font-size: clamp(23px, 2.2vw, 30px); font-weight: 800; letter-spacing: -0.02em; line-height: 1.35; }
.news p { color: var(--sub); }
.news li.plain { grid-template-columns: 1fr; }
.news h3 a { text-decoration: none; }
.news h3 a:hover { text-decoration: underline; }
.news p + p { margin-top: 8px; }
.news .go-link { margin-top: 12px; font-weight: 700; }
.pastor.solo { grid-template-columns: 1fr; max-width: 46em; }
.news .todo { margin-top: 20px; }

/* 하위 페이지 */
.head { position: relative; }
.head > img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.head::after { content: ""; position: absolute; inset: 0; background: linear-gradient(90deg, rgb(0 32 17 / .88) 20%, rgb(0 32 17 / .45)); }
.head .wrap { position: relative; z-index: 1; }
.head { padding-block: clamp(72px, 9vw, 132px) calc(clamp(64px, 7vw, 104px) + 4.5vw); clip-path: polygon(0 0, 100% 0, 100% calc(100% - 4.5vw), 0 100%); }
.head h1 { font-size: clamp(36px, 5.4vw, 76px); }
.head h1 .u { color: var(--green); vertical-align: -.17em; }
.head p { margin-top: 26px; max-width: 34em; font-size: clamp(18px, 1.8vw, 23px); color: #d5e3db; }
.sec { padding-block: var(--space); }
.sec.tint { background: var(--mist); }
.two { display: grid; grid-template-columns: 5fr 7fr; gap: 36px clamp(32px, 5vw, 80px); align-items: start; }
.sec h2 .u { color: var(--leaf); }
.sec .todo { margin-top: 14px; }
.lines > li { padding-block: clamp(24px, 2.6vw, 36px); border-top: 2px solid var(--deep); }
.lines > li:last-child { border-bottom: 2px solid var(--deep); }
.lines h3 { font-size: clamp(24px, 2.3vw, 32px); font-weight: 800; letter-spacing: -0.035em; line-height: 1.35; }
.lines p { margin-top: 10px; font-size: clamp(17px, 1.4vw, 19px); color: var(--sub); }
.steps li > div strong { display: block; font-size: clamp(21px, 2vw, 28px); font-weight: 800; letter-spacing: -0.02em; line-height: 1.4; }
.steps li > div p { margin-top: 6px; color: #bcd0c4; }
.facts { display: grid; grid-template-columns: repeat(3, 1fr); gap: 32px clamp(24px, 4vw, 64px); }
.facts dt { font-weight: 800; color: var(--leaf); }
.facts dd { margin: 4px 0 0; font-size: clamp(21px, 1.75vw, 25px); font-weight: 800; letter-spacing: -0.03em; line-height: 1.4; }
.go { display: grid; grid-template-columns: repeat(4, 1fr); gap: 28px clamp(20px, 3vw, 44px); margin-top: clamp(36px, 4vw, 60px); }
.go li { padding-top: 20px; border-top: 6px solid var(--green); }
.go small { font-size: 18px; font-weight: 800; color: var(--leaf); }
.go h3 { margin: 4px 0 8px; font-size: clamp(26px, 2.5vw, 36px); font-weight: 800; letter-spacing: -0.035em; line-height: 1.3; }
.go p { color: var(--sub); }
.greeting { display: grid; grid-template-columns: 4fr 7fr; gap: 40px clamp(36px, 6vw, 96px); align-items: start; }
.greeting .slot { aspect-ratio: 4 / 5; max-width: 420px; margin-bottom: 28px; }
.greeting h2 small, .creed h2 small { display: block; margin-bottom: 8px; font-size: 18px; font-weight: 700; letter-spacing: 0; color: var(--leaf); }
.creed h2 small { color: var(--green); }
.greeting ul { margin-top: 16px; color: var(--sub); font-size: 16px; }
.greet { display: grid; gap: 18px; max-width: 36em; line-height: 1.85; }
.greet blockquote { margin: 10px 0; padding: 26px 28px; border-radius: 14px; background: #fff; }
.greet blockquote p { font-size: 1.12em; font-weight: 500; }
.greet cite { display: block; margin-top: 10px; font-style: normal; font-size: 16px; color: var(--leaf); }
.greet .sign { margin-top: 14px; }
.lyric { columns: 2; column-gap: 48px; font-size: 19px; line-height: 1.85; }
.lyric p { break-inside: avoid; padding-bottom: 28px; }
.lines p + p { margin-top: 10px; }
.faq details { border-top: 2px solid var(--deep); }
.faq details:last-child { border-bottom: 2px solid var(--deep); }
.faq summary { display: flex; justify-content: space-between; align-items: center; gap: 20px; min-height: 76px; padding-block: 16px; font-size: clamp(20px, 1.9vw, 26px); font-weight: 800; letter-spacing: -0.03em; line-height: 1.4; cursor: pointer; list-style: none; }
.faq summary::-webkit-details-marker { display: none; }
.faq summary::after { content: "+"; flex: none; font-size: 34px; font-weight: 400; line-height: 1; color: var(--leaf); }
.faq details[open] summary::after { content: "−"; }
.faq details > div { padding-bottom: 28px; color: var(--sub); }
.call { background: var(--sky); }
.call .wrap { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 28px 48px; padding-block: clamp(56px, 6vw, 88px); }
.clips { display: grid; grid-template-columns: repeat(3, 1fr); gap: 32px clamp(18px, 2vw, 28px); margin-top: clamp(32px, 4vw, 56px); }
.under { display: flex; flex-wrap: wrap; align-items: center; gap: 14px; margin-top: 28px; }
.under .todo { margin: 0; }
/* 지도 */
.mapbig { --x: -100px; --y: -140px; position: relative; height: clamp(460px, 44vw, 640px); overflow: hidden; background: #edf2ee; }
.way .map { background: #edf2ee; overflow: hidden; }
.mapbig > svg, .way .map > svg { position: absolute; left: calc(50% + var(--x, 0px)); top: calc(50% + var(--y, 0px)); width: 2400px; height: 1400px; max-width: none; overflow: visible; transform: translate(-50%, -50%); fill: none; stroke: none; stroke-linecap: round; stroke-linejoin: round; }
.way .pin { top: calc(50% + 14px); width: 116px; height: 76px; transform: translateX(-50%); }
.way .pin::after { content: ""; position: absolute; left: 50%; bottom: 100%; border: 11px solid transparent; border-bottom-color: var(--deep); border-top: 0; transform: translateX(-50%); }
.way .pin .logo { width: 88px; }
svg .park { fill: #cbe6d3; }
svg .house { fill: #dde5df; stroke: #cdd8d0; stroke-width: 1; }
svg .home { fill: var(--green); stroke: var(--leaf); stroke-width: 2; }
svg .lane { stroke: #fff; stroke-width: 7; }
svg .mid { stroke: #fff; stroke-width: 12; }
svg .main { stroke: #fff; stroke-width: 26; }
svg .edge { stroke: #c4d0c7; }
svg .lane.edge { stroke-width: 9; }
svg .mid.edge { stroke-width: 14; }
svg .main.edge { stroke-width: 29; }
svg text { fill: #46594e; stroke: #fff; stroke-width: 4; paint-order: stroke; font: 500 13px var(--sans); text-anchor: middle; }
svg text.road { font-size: 16px; font-weight: 700; }
svg .sta rect { fill: #fff; stroke: var(--deep); stroke-width: 2; }
svg .sta text { fill: var(--deep); stroke: none; font-size: 17px; font-weight: 700; }
svg .route { stroke: #fff; stroke-width: 11; }
svg .route + .route { stroke: var(--leaf); stroke-width: 6; }
.mapbig .pin { position: absolute; left: calc(50% + var(--x)); top: calc(50% + var(--y) + 14px); display: grid; place-items: center; width: 116px; height: 76px; border-radius: 14px; background: var(--deep); color: #fff; transform: translateX(-50%); }
.mapbig .pin::after { content: ""; position: absolute; left: 50%; bottom: 100%; border: 11px solid transparent; border-bottom-color: var(--deep); border-top: 0; transform: translateX(-50%); }
.mapbig .pin .logo { width: 88px; }
.mapbig .stop { position: absolute; left: calc(50% + var(--x) + @@SX@@px); top: calc(50% + var(--y) + @@SY@@px); width: 22px; height: 22px; border: 5px solid var(--deep); border-radius: 50%; background: #fff; transform: translate(-50%, -50%); }
.mapbig .stop b { position: absolute; right: 24px; top: 50%; padding: 6px 12px; border-radius: 8px; background: var(--deep); color: #fff; font-size: 16px; line-height: 1.4; text-align: right; white-space: nowrap; transform: translateY(-50%); }
.mapbig .stop small { display: block; font-size: 14px; font-weight: 500; }
.addr h1 { font-size: clamp(30px, 4vw, 54px); }
.addr p { margin: 20px 0 28px; font-size: clamp(19px, 1.8vw, 24px); font-weight: 600; }
.shepherd { padding-block: var(--space); background: var(--mist); }

@media (max-width: 900px) {
  .greeting { grid-template-columns: 1fr; }
  .lyric { columns: 1; }
  .two, .facts, .clips, .news li { grid-template-columns: 1fr; }
  .steps.brief ol { grid-template-columns: 1fr 1fr; }
  .head::after { background: rgb(0 32 17 / .68); }
  .go { grid-template-columns: 1fr 1fr; }
  }
@media (max-width: 900px) { .way .pin { top: 204px; } }
@media (max-width: 520px) { .mapbig { --x: -60px; } .go { grid-template-columns: 1fr; } }

/* PC: 섹션 하나가 한 화면에 들어오도록 세로 간격을 줄입니다 */
@media (min-width: 901px) {
  :root { --space: clamp(48px, 4.6vw, 72px); }
  .hero .wrap { min-height: min(640px, calc(100svh - 76px)); padding-block: 48px 64px; }
  .time { clip-path: polygon(0 0, 100% 0, 100% calc(100% - 3vw), 0 100%); }
  .time .wrap { padding-block: 44px calc(44px + 3vw); }
  .welcome p { margin: 20px 0 24px; }
  .photos { grid-template-rows: repeat(12, 32px); }
  .steps { padding-top: calc(var(--space) + 3vw); clip-path: polygon(0 3vw, 100% 0, 100% 100%, 0 100%); }
  .steps ol, .hold ul, .go, .clips { margin-top: 36px; }
  .way .wrap { min-height: 520px; }
  .head { padding-block: 72px calc(56px + 3vw); clip-path: polygon(0 0, 100% 0, 100% calc(100% - 3vw), 0 100%); }
  .head p { margin-top: 18px; }
  .lines > li { padding-block: 20px; }
  .lines p { margin-top: 6px; }
  .lines p + p { margin-top: 6px; }
  .vision { padding-bottom: calc(var(--space) + 3vw); }
  .vision .say, .vision blockquote { margin-top: 20px; }
  .vision + .walk { margin-top: -3vw; }
  .walk { padding-top: calc(var(--space) + 3vw); clip-path: polygon(0 3vw, 100% 0, 100% 100%, 0 100%); }
  .walk ol { margin-top: 0; }
  .walk li { min-height: clamp(500px, calc(100svh - 76px), 620px); padding-block: 28px; }
  .walk li:first-child { min-height: clamp(400px, calc(100svh - 136px - var(--space) - 3vw), 500px); }
  .walk small { width: 56px; height: 34px; margin-bottom: 24px; font-size: 21px; }
  .walk h3 { font-size: clamp(64px, 6vw, 88px); }
  .walk h4 { margin-top: 20px; font-size: clamp(24px, 2.1vw, 30px); }
  .walk p { margin-top: 10px; font-size: clamp(17px, 1.3vw, 19px); line-height: 1.7; }
  .walk p + h4 { margin-top: 28px; }
  .greeting .slot { max-width: 320px; }
  .greet { gap: 14px; line-height: 1.75; }
  .greet blockquote { margin: 4px 0; padding: 20px 24px; }
  .lyric { font-size: 18px; line-height: 1.75; }
  .lyric p { padding-bottom: 20px; }
  .faq summary { min-height: 60px; padding-block: 12px; font-size: clamp(19px, 1.6vw, 22px); }
  .faq details > div { padding-bottom: 20px; }
  .call .wrap { padding-block: 44px; }
  footer { padding-block: 40px; }
  .mapbig { --y: -160px; height: clamp(500px, 36vw, 540px); }
}
@media (min-width: 1100px) {
  .lines.cols { display: grid; grid-template-columns: 1fr 1fr; column-gap: 40px; border-bottom: 2px solid var(--deep); }
  .lines.cols > li:last-child { border-bottom: 0; }
}
'''
css = re.sub(r'letter-spacing: -0?\.0[3-9]\d*em', 'letter-spacing: -0.022em', css)
css += '''
body { font-variant-numeric: lining-nums proportional-nums; }
'''
css = css.replace('@@SX@@', f'{WALK[0][0]:.0f}').replace('@@SY@@', f'{WALK[0][1]:.0f}')
wr('style.css', css)
PREVIEW_JS = '''// 시안 도구: 표시 여부를 다른 페이지에서도 유지
const save = (k, v) => { try { localStorage.setItem(k, v); } catch {} };
const load = k => { try { return localStorage.getItem(k); } catch { return null; } };
const marks = document.querySelector("#marks");
marks.checked = load("asur-marks") !== "off";
marks.addEventListener("change", () => save("asur-marks", marks.checked ? "on" : "off"));

'''
wr('script.js', '''// 모바일 메뉴: 누르면 닫기
document.querySelectorAll(".more a").forEach(a => a.addEventListener("click", () => a.closest("details").open = false));

''' + (PREVIEW_JS if args.preview else '') + r'''// 첫 화면 영상: 멈춤 버튼, 움직임 줄이기 설정을 쓰는 분께는 정지 화면
const film = document.querySelector(".hero video"), stop = document.querySelector(".hero .stop");
if (film) {
  const label = () => { stop.textContent = film.paused ? "영상 재생" : "영상 멈춤"; };
  film.addEventListener("play", label); film.addEventListener("pause", label);
  stop.addEventListener("click", () => film.paused ? film.play() : film.pause());
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) { film.autoplay = false; film.pause(); }
  label();
}

// PC: 휠을 멈췄을 때 다음 섹션이 가까우면 그 자리에 맞춰 살짝 멈추기. 지나온 쪽으로는 되돌리지 않습니다.
const wide = matchMedia("(min-width: 901px) and (min-height: 560px) and (prefers-reduced-motion: no-preference)");
let timer;
addEventListener("wheel", e => {
  clearTimeout(timer);
  if (!wide.matches || e.ctrlKey || !e.deltaY) return;
  const down = e.deltaY > 0;
  timer = setTimeout(() => {
    const top = document.querySelector("header").offsetHeight, reach = innerHeight * .4;
    const gaps = [...document.querySelectorAll("section:not(.call), .walk li:not(:first-child)")]
      .map(s => Math.round(s.getBoundingClientRect().top - top))
      .filter(g => down ? g > 3 && g < reach : g < -3 && g > -reach);
    if (gaps.length) scrollBy({ top: down ? Math.min(...gaps) : Math.max(...gaps), behavior: "smooth" });
  }, 170);
}, { passive: true });
''')

IG = 'https://www.instagram.com/lighthouse_seocho_asurchurch/'
INSTA, KAKAO, THREADS, BLOG = (link(BASIC.get(k)) for k in ('instagram', 'kakao', 'threads', 'blog'))
YT = 'https://www.youtube.com/@lighthouse.seocho'
def clips(count):
    return ''.join(f'<a class="clip" href="https://www.youtube.com/watch?v={esc(s["id"])}" target="_blank" rel="noopener"><span class="pic"><img src="images/sermon-{esc(s["id"])}.jpg" alt=""></span><strong>{esc(s["title"])}</strong><span>{esc(s["info"])}</span></a>' for s in saved('sermons')[:count])
def pic(key, alt='', at=''):
    p = photo(PICS.get(key))
    return f'<img src="{p}" alt="{alt}"' + (f' style="object-position:{at}"' if at else '') + '>' if p else ''
def items(value):
    return ''.join(f'<li><h3>{esc(r.get("title") or "")}</h3>{prose(r.get("text"))}</li>\n' for r in rows(value))
NAV = [('about.html', '교회소개'), ('worship.html', '예배와 말씀'), ('location.html', '오시는 길')]
SYM = re.search(r'<svg width="0".*?</svg>', src, re.S).group(0)
SYM = re.sub(r'  <symbol id="([lr])".*', lambda m: '  ' + LG[m.group(1)], SYM)
SYM = re.sub(r'  <symbol id="roads".*\n', '', SYM)
FOOT = re.search(r'<footer.*?</footer>', src, re.S).group(0)
# 서비스 로고 모양(simple-icons). 모양과 비율은 바꾸지 않습니다.
ICONS = {
    'kakao': 'M22.125 0H1.875C.8394 0 0 .8394 0 1.875v20.25C0 23.1606.8394 24 1.875 24h20.25C23.1606 24 24 23.1606 24 22.125V1.875C24 .8394 23.1606 0 22.125 0zM12 18.75c-.591 0-1.1697-.0413-1.7317-.1209-.5626.3965-3.813 2.6797-4.1198 2.7225 0 0-.1258.0489-.2328-.0141s-.0876-.2282-.0876-.2282c.0322-.2198.8426-3.0183.992-3.5333-2.7452-1.36-4.5701-3.7686-4.5701-6.5135C2.25 6.8168 6.6152 3.375 12 3.375s9.75 3.4418 9.75 7.6875c0 4.2457-4.3652 7.6875-9.75 7.6875zM8.0496 9.8672h-.8777v3.3417c0 .2963-.2523.5372-.5625.5372s-.5625-.2409-.5625-.5372V9.8672h-.8777c-.3044 0-.552-.2471-.552-.5508s.2477-.5508.552-.5508h2.8804c.3044 0 .552.2471.552.5508s-.2477.5508-.552.5508zm10.9879 2.9566a.558.558 0 0 1 .108.4167.5588.5588 0 0 1-.2183.371.5572.5572 0 0 1-.3383.1135.558.558 0 0 1-.4493-.2236l-1.3192-1.7479-.1952.1952v1.2273a.5635.5635 0 0 1-.5627.5628.563.563 0 0 1-.5625-.5625V9.3281c0-.3102.2523-.5625.5625-.5625s.5625.2523.5625.5625v1.209l1.5694-1.5694c.0807-.0807.1916-.1252.312-.1252.1404 0 .2814.0606.3871.1661.0985.0984.1573.2251.1654.3566.0082.1327-.036.2542-.1241.3425l-1.2818 1.2817 1.3845 1.8344zm-8.3502-3.5023c-.095-.2699-.3829-.5475-.7503-.5557-.3663.0083-.6542.2858-.749.5551l-1.3455 3.5415c-.1708.5305-.0217.7272.1333.7988a.8568.8568 0 0 0 .3576.0776c.2346 0 .4139-.0952.4678-.2481l.2787-.7297 1.7152.0001.2785.7292c.0541.1532.2335.2484.4681.2484a.8601.8601 0 0 0 .3576-.0775c.1551-.0713.3041-.2681.1329-.7999l-1.3449-3.5398zm-1.3116 2.4433l.5618-1.5961.5618 1.5961H9.3757zm5.9056 1.3836c0 .2843-.2418.5156-.5391.5156h-1.8047c-.2973 0-.5391-.2314-.5391-.5156V9.3281c0-.3102.2576-.5625.5742-.5625s.5742.2523.5742.5625v3.3047h1.1953c.2974 0 .5392.2314.5392.5156z',
    'instagram': 'M7.0301.084c-1.2768.0602-2.1487.264-2.911.5634-.7888.3075-1.4575.72-2.1228 1.3877-.6652.6677-1.075 1.3368-1.3802 2.127-.2954.7638-.4956 1.6365-.552 2.914-.0564 1.2775-.0689 1.6882-.0626 4.947.0062 3.2586.0206 3.6671.0825 4.9473.061 1.2765.264 2.1482.5635 2.9107.308.7889.72 1.4573 1.388 2.1228.6679.6655 1.3365 1.0743 2.1285 1.38.7632.295 1.6361.4961 2.9134.552 1.2773.056 1.6884.069 4.9462.0627 3.2578-.0062 3.668-.0207 4.9478-.0814 1.28-.0607 2.147-.2652 2.9098-.5633.7889-.3086 1.4578-.72 2.1228-1.3881.665-.6682 1.0745-1.3378 1.3795-2.1284.2957-.7632.4966-1.636.552-2.9124.056-1.2809.0692-1.6898.063-4.948-.0063-3.2583-.021-3.6668-.0817-4.9465-.0607-1.2797-.264-2.1487-.5633-2.9117-.3084-.7889-.72-1.4568-1.3876-2.1228C21.2982 1.33 20.628.9208 19.8378.6165 19.074.321 18.2017.1197 16.9244.0645 15.6471.0093 15.236-.005 11.977.0014 8.718.0076 8.31.0215 7.0301.0839m.1402 21.6932c-1.17-.0509-1.8053-.2453-2.2287-.408-.5606-.216-.96-.4771-1.3819-.895-.422-.4178-.6811-.8186-.9-1.378-.1644-.4234-.3624-1.058-.4171-2.228-.0595-1.2645-.072-1.6442-.079-4.848-.007-3.2037.0053-3.583.0607-4.848.05-1.169.2456-1.805.408-2.2282.216-.5613.4762-.96.895-1.3816.4188-.4217.8184-.6814 1.3783-.9003.423-.1651 1.0575-.3614 2.227-.4171 1.2655-.06 1.6447-.072 4.848-.079 3.2033-.007 3.5835.005 4.8495.0608 1.169.0508 1.8053.2445 2.228.408.5608.216.96.4754 1.3816.895.4217.4194.6816.8176.9005 1.3787.1653.4217.3617 1.056.4169 2.2263.0602 1.2655.0739 1.645.0796 4.848.0058 3.203-.0055 3.5834-.061 4.848-.051 1.17-.245 1.8055-.408 2.2294-.216.5604-.4763.96-.8954 1.3814-.419.4215-.8181.6811-1.3783.9-.4224.1649-1.0577.3617-2.2262.4174-1.2656.0595-1.6448.072-4.8493.079-3.2045.007-3.5825-.006-4.848-.0608M16.953 5.5864A1.44 1.44 0 1 0 18.39 4.144a1.44 1.44 0 0 0-1.437 1.4424M5.8385 12.012c.0067 3.4032 2.7706 6.1557 6.173 6.1493 3.4026-.0065 6.157-2.7701 6.1506-6.1733-.0065-3.4032-2.771-6.1565-6.174-6.1498-3.403.0067-6.156 2.771-6.1496 6.1738M8 12.0077a4 4 0 1 1 4.008 3.9921A3.9996 3.9996 0 0 1 8 12.0077',
    'youtube': 'M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z',
    'threads': 'M18.263 11.097c-.03-3.486-1.92-5.586-5.111-5.586-2.13 0-3.922.963-4.863 2.499l2.062 1.438c.535-.843 1.272-1.543 2.628-1.543 1.528 0 2.318.85 2.544 2.431a15 15 0 0 0-2.236-.173c-4.125 0-6.068 1.867-6.068 4.336s1.943 3.99 4.804 3.99c3.139 0 5.013-2.115 5.781-4.735.798.361 1.348 1.204 1.348 2.47 0 3.387-3.907 5.232-7.22 5.232-4.885 0-8.077-3.207-8.077-8.424 0-6.392 4.223-10.487 9.9-10.487 3.808 0 5.69 1.671 6.97 3.914l2.108-1.475C21.44 2.078 18.331 0 13.663 0 6.227 0 1.168 5.277 1.168 12.934c0 7 4.953 11.066 10.856 11.066 4.878 0 9.809-2.846 9.809-7.716 0-2.545-1.46-4.231-3.569-5.187m-6.33 4.855c-1.077 0-2.026-.512-2.026-1.453 0-1.483 1.822-1.934 3.606-1.934.678 0 1.34.045 1.927.173-.422 1.927-1.671 3.215-3.508 3.214Z',
}
def channel(name, url, icon=''):
    if not url: return ''
    if not icon: return f'<a class="text" {attrs(url)}>{name}</a>'
    return f'<a {attrs(url)} aria-label="{name}" title="{name}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{ICONS[icon]}"/></svg></a>'
CHANNELS = channel('카카오톡 채널', KAKAO, 'kakao') + channel('인스타그램', INSTA, 'instagram') + channel('유튜브', YT, 'youtube') + channel('스레드', THREADS, 'threads') + channel('블로그', BLOG)
FOOT = re.sub(r'(<nav aria-label="채널">).*?(</nav>)', lambda m: m[1] + CHANNELS + m[2], FOOT, flags=re.S)
MAPS = re.search(r'<div class="row"><a class="btn fill" href="https://map\.naver.*?</div>', src, re.S).group(0)
OSM = re.search(r'<a class="osm".*?</a>', src, re.S).group(0)
T = lambda s: f'<span class="todo">{s}</span>'
BAR = '<div class="bar"><div class="wrap"><span>홈페이지 시안</span><div class="tools"><label><input type="checkbox" id="marks" checked>준비할 내용 표시</label></div></div></div>\n\n' if args.preview else ''

def share(name, title, desc):
    if not args.url: return ''
    base = args.url.rstrip('/') + '/'
    return f'''<link rel="canonical" href="{esc(base + ('' if name == 'index.html' else name))}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="AS(U)R CHURCH 애즈유아처치">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{esc(base)}images/hero-wide.jpg">
'''

def page(name, title, desc, main):
    if not args.preview: main = re.sub(r'<span class="todo">.*?</span>', '', main)
    links = ''.join(f'<a href="{h}"{" aria-current=page" if h == name else ""}>{t}</a>' for h, t in NAV)
    wr(name, fill(f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{share(name, title, desc)}<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/fonts-archive/GyeonggiTitle/subsets/GyeonggiTitle-dynamic-subset.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/fonts-archive/GyeonggiBatang/subsets/GyeonggiBatang-dynamic-subset.css">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@1&display=swap">
<link rel="icon" href="images/icon.svg">
<link rel="stylesheet" href="style.css">
</head>
<body>

{SYM}

{BAR}<header>
  <div class="wrap">
    <a class="home" href="index.html" aria-label="AS(U)R CHURCH 홈"><span class="logo"></span></a>
    <nav class="links" aria-label="주 메뉴">{links}</nav>
    <a class="btn fill" href="visit.html"{" aria-current=page" if name == "visit.html" else ""}>처음 오신 분</a>
    <details class="more"><summary>메뉴</summary><nav aria-label="모바일 메뉴">{links}</nav></details>
  </div>
</header>

<main id="top">
{main.strip()}
</main>

{FOOT}

<script src="script.js"></script>
</body>
</html>
'''))

# ── 홈 ──
home = re.search(r'<main id="top">(.*?)</main>', src, re.S).group(1)
home = home.replace('<svg class="map" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><g><path d="@@MINOR@@"/><path class="big" d="@@MAJOR@@"/></g></svg>', f'<div class="map">{svgmap(760, 480)}</div>')
home = home.replace('href="#welcome"', 'href="visit.html"').replace('href="#word"', 'href="worship.html"').replace('href="#way"', 'href="location.html"')
home = home.replace(T('걸음마다 두세 문장의 설명 필요'), '<a class="btn" style="margin-top:28px" href="about.html#steps">네 걸음 자세히 보기</a>')
def swap(a, b):
    global home
    assert home.count(a) == 1, (a[:70], home.count(a)); home = home.replace(a, b)
home = re.sub(r'(<section class="hero dark">\s*)<svg.*?</svg>', r'\1<video autoplay muted loop playsinline poster="images/hero-wide.jpg" aria-hidden="true"><source src="images/hero-tall.mp4" type="video/mp4" media="(max-aspect-ratio: 1/1)"><source src="images/hero-wide.mp4" type="video/mp4"></video>\n  <button class="stop" type="button">영상 멈춤</button>', home, count=1, flags=re.S)
swap(T('예배 사진이나 영상이 오면 배경에 넣습니다'), '')
swap(f'href="{IG}"', f'href="{KAKAO or "visit.html"}"')
swap('궁금한 점 물어보기', '카카오톡으로 물어보기')
swap(f"<div>{T('문의 연락처 필요. 지금은 인스타그램으로 연결됩니다')}</div>", '')
for name, key, at in (('예배 사진', 'welcome1', ''), ('교제 사진', 'welcome2', '62% 50%'), ('환영 사진', 'welcome3', '')):
    swap(f'<div class="slot">{T(name)}</div>', f'<div class="slot">{pic(key, "애즈유아처치의 모습", at)}</div>')
face = photo(PASTOR.get('photo'))
NAME = esc(PASTOR.get('name') or '')
CAREER = [f'<li>{esc(x)}</li>' for x in PASTOR.get('career') or [] if x]
SLOT = f'<div class="slot"><img src="{face}" alt="{NAME} 담임목사"></div>' if face else f'<div class="slot">{T("담임목사 사진 필요")}</div>' if args.preview else ''
home, n = re.subn(r'<div class="pastor">\s*<div class="slot">.*?</div>', lambda m: f'<div class="pastor{"" if SLOT else " solo"}">{SLOT}', home, flags=re.S)
assert n == 1
home, n = re.subn(r'(<small>담임목사</small>)이진우', lambda m: m[1] + NAME, home)
assert n == 1
home, n = re.subn(r'<ul>\s*<li>Word of Life.*?</ul>', lambda m: f'<ul>{"".join(CAREER[:3])}</ul>', home, flags=re.S)
assert n == 1
feed = news(photo) + ''.join(f'<li class="plain"><div><small>{" · ".join(filter(None, ["블로그", ". ".join(str(int(x)) for x in p["date"].split("-")) + "." if p["date"] else ""]))}</small><h3><a {attrs(link(p["link"]))}>{esc(p["title"])}</a></h3></div></li>' for p in (saved('blog') if BLOG else []) if link(p['link']))
home, n = re.subn(r'(<section class="news".*?<ul>).*?(</ul>).*?(</div>\s*</section>)', lambda m: m[1] + feed + m[2] + m[3], home, flags=re.S)
assert n == 1
if not feed: home = re.sub(r'<section class="news".*?</section>', '', home, flags=re.S)
swap(T('인사말 필요 (두세 문장)'), f'<div style="margin-top:20px">{prose(PASTOR.get("short"))}</div><p style="margin-top:16px"><a href="about.html#greeting">인사말 전문 보기</a></p>')
swap(T('가까운 역과 출구, 주차 안내 필요'), '<p style="margin-top:20px"><a href="location.html">양재역 2번 출구에서 걸어서 약 6분</a></p>')
swap('성찬으로 십자가의 은혜를 기념합니다.', '십자가의 은혜를 함께 기억합니다.')
swap('제자 훈련', '제자 훈련과 공동체 훈련')
swap(T('지도 속 로고는 대략적인 위치입니다'), '')
swap(f'<div class="video slot">{T("유튜브 채널 주소 필요. 최근 설교 영상 자리입니다")}</div>', clips(1))
swap('최근 설교로 먼저 만나요.</p>', f'최근 설교로 먼저 만나요.</p><a class="btn" style="margin-top:28px" href="{YT}" target="_blank" rel="noopener">유튜브 채널 보기</a>')
page('index.html', 'AS(U)R CHURCH 애즈유아처치', '있는 모습 그대로, 오세요. ' + WHEN + ', 서울 서초구 강남대로43길 17, 3층', home)

# ── 교회소개 ──
sign = [inline(x) for x in (PASTOR.get('sign') or '').strip().split('\n') if x.strip()]
SIGN = '<br>'.join(sign[:-1] + [f'<strong>{sign[-1]}</strong>']) if sign else ''
# 네 걸음: 브랜딩 파일(ASUR CHURCH BRANDING_PPT.pdf) 15~18쪽의 글, 배경, 영문 제목입니다. 말투만 '~합니다'로 바꿨습니다.
STEPS = [
    [('구원의 초청', ['우리를 있는 그대로 받아주신 사랑(은혜)으로 비롯된 구원의 초청은,\n복음을 단순히 "좋은 소식"으로 정의하는 데 그치지 않고,\n복음(전적인 은혜)의 능력과 의미를 우리 삶에 연결하여 구체적으로 이해합니다.'])],
    [('구원의 확신 사역', ['개인의 신앙과 교회 공동체의 삶에서 매우 중요한 주제로서,\n자신이 예수 그리스도를 통하여 구원받았다는 사실을 확신하도록 돕고,\n하나님과의 온전한 관계에서 오는 평안과 기쁨을 경험하며,\n성도로서의 삶을 풍성하게 만듭니다.'])],
    [('제자 훈련 사역', ['예수 그리스도의 제자가 되는 것과 더불어 다른 사람을 세우는 과정을 체계적으로 돕고,\n단순히 신앙 지식을 가르치는 데 그치지 않고, 삶의 변화와 실천을 목표로 합니다.',
                  '설명 : "그리스도를 따르는 삶을 배우고, 다른 사람에게 본을 보이며, 삶으로 그리스도를 닮아가도록 돕는 과정"입니다.\n이는 예수를 믿고 구원받는 것에 머물지 않고, 신앙과 행동의 전인격적인 성숙을 의미합니다.']),
     ('공동체 훈련 사역', ['예수 그리스도 안에서 하나의 융합된 공동체로서 서로 사랑하고,\n격려하여 믿음의 성장을 돕고, 복음 전파를 위해 준비합니다.'])],
    [('복음전파 사역', ['공동체 안에서 훈련된 성도는,\n우리를 있는 그대로 받아 주셨던 하나님의 사랑(은혜)을\n말(복음의 핵심)과 행동(헌신,섬김)으로 있는 그대로 전합니다.'])],
]
def step(i, parts):
    a = json.loads(rd('steps.json'))[str(i)]
    art = ''.join(f'<path transform="matrix(83,0,0,-83,{x},68)" d="{d}"/>' for x, d in a['glyphs'])
    title = f'<svg viewBox="-2 0 {a["width"] + 4} 90" style="width:{(a["width"] + 4) / 90:.3f}em" role="img" aria-label="{a["text"]}">{art}</svg>'
    text = ''.join(f'<h4>{h}</h4>' + ''.join(f'<p{" class=note" if n else ""}>{esc(p, quote=False).replace(chr(10), "<br> ")}</p>' for n, p in enumerate(ps)) for h, ps in parts)
    return f'<li style="background-image:url(images/step-{i}.svg)"><small>{i}</small><h3>{title}</h3>{text}</li>\n'
# 네 걸음 아래: 같은 파일 22쪽 '존귀한 자의 라이프 서클'. (번호, 걸음, 이름, 가로, 세로) 자리는 원본 좌표. 원본의 3번과 4번은 네 걸음에 맞춰 하나로 묶었습니다
ART = json.loads(rd('circle.json'))
def outline(n, size):
    a = json.loads(rd('steps.json'))[str(n)]
    return f'<svg class="as" viewBox="-2 0 {a["width"] + 4} 90" style="--w:{(a["width"] + 4) / 90:.3f}" role="img" aria-label="{a["text"]}">' + ''.join(f'<path transform="matrix(83,0,0,-83,{x},68)" d="{d}"/>' for x, d in a['glyphs']) + '</svg>'
RING = [(1, 1, '구원의 초청', 416, 232), (2, 2, '구원의 확신 사역', 130, 435), (3, 3, '제자 훈련 사역<br>공동체 훈련 사역', 455, 458), (4, 4, '복음전파 사역', 731, 207)]
ring = ''.join(f'<li style="--x:{x};--y:{y - 75}"><svg class="no" viewBox="-1 -19 14 21" role="img" aria-label="{n}"><path transform="scale(24,-24)" d="{ART["digits"][str(n)]}"/></svg>{outline(k, 24)}<span>{name}</span></li>\n' for n, k, name, x, y in RING)
spots = ''.join(f'<text x="{x}" y="{y}">{n}</text>' for n, x, y in ((1, 440, 262), (2, 128, 470), (3, 494, 587), (4, 790, 236)))
CIRCLE = f'''<section class="circle" id="life"><div class="stage">
  <h2>존귀한 자의<br> 라이프 서클</h2>
  <p class="eng" role="img" aria-label="THE LIFE CIRCLE of the noble"><b>THE LIFE CIRCLE</b><svg viewBox="-3 -36 182 52" aria-hidden="true">{''.join(f'<path transform="matrix(44,0,0,-44,{x},0)" d="{d}"/>' for x, d in ART['noble'])}</svg></p>
  <svg class="ring" viewBox="0 75 1024 600" aria-hidden="true">{ART['lines']}<g>{ART['logo']}</g><g class="spots">{''.join(f'<circle cx="{x}" cy="{y}" r="9"/>' for x, y in ((425, 210.3), (91.6, 454.5), (489.7, 612.7), (826.3, 193)))}{spots}</g></svg>
  <ol>
{ring}  </ol>
</div></section>'''
li = ''.join(step(i, parts) for i, parts in enumerate(STEPS, 1))
page('about.html', '교회소개 | AS(U)R CHURCH 애즈유아처치', '하나님의 사랑을 기억하며 복음을 삶으로 이어 가는 애즈유아처치를 소개합니다.', f'''
<section class="head dark">{pic('about', '', '50% 60%')}<div class="wrap">
  <h1>우리를 @@L@@<em>그대로</em>@@R@@<br>받아 주신 사랑</h1>
  <p>애즈유아처치는 그 사랑을 기억하며, 전적인 은혜의 복음을 삶에 연결하고 실천하는 데 애쓰는 교회입니다.</p>
</div></section>

<section class="sec"><div class="wrap two">
  <h2>애즈유아<br>이야기</h2>
  <ul class="lines">
{items(ABOUT.get('stories'))}
  </ul>
</div></section>

<section class="vision"><div class="wrap">
  <h2>Just come as @@LE@@<em>you</em>@@R@@ are</h2>
  <p class="say">존귀함은 존귀하신 우리 주 예수 그리스도께서 우리를 있는 그대로 받아 주시는 사랑에서 시작됩니다.</p>
  <blockquote>존귀한 자는 존귀한 일을 계획하나니 그는 항상 존귀한 일에 서리라<br><strong>이사야 32:8</strong></blockquote>
</div></section>

<section class="walk dark" id="steps">
  <h2>이름에 담긴 네 걸음</h2>
  <ol>
{li}  </ol>
  <p class="end">그리고 다시, 누군가를 향한 초청으로 이어집니다.</p>
</section>

{CIRCLE}

<section class="sec"><div class="wrap two">
  <div><h2>모이는 교회,<br>흩어지는 사명</h2><div class="photo side">{pic('mission', '애즈유아처치의 모습')}</div></div>
  <ul class="lines">
    <li><h3>개인의 책임, 제자훈련</h3><p>말씀을 듣는 데 그치지 않고 삶으로 살아내며, 그리스도를 본받는 제자로 자랍니다.</p><p>고린도전서 11:1, 야고보서 1:22</p></li>
    <li><h3>공동체의 책임, 선교와 구제</h3><p>복음을 전하고, 어려운 이웃을 돌보는 일에 함께합니다.</p><p>마태복음 28:18-20, 야고보서 1:27</p></li>
  </ul>
</div></section>

<section class="sec tint" id="greeting"><div class="wrap greeting">
  <div class="who">
    {SLOT}
    <h2><small>담임목사</small>{NAME}</h2>
    <ul>{''.join(CAREER)}</ul>
  </div>
  <div class="greet">
{prose(PASTOR.get('greeting'))}
<p class="sign">{SIGN}</p>
  </div>
</div></section>

<section class="sec"><div class="wrap two">
  <h2>@@L@@<em>함께</em>@@R@@하는<br>교회</h2>
  <ul class="lines">
{items(ABOUT.get('partners'))}
  </ul>
</div></section>

<section class="sec dark creed" id="creed"><div class="wrap two">
  <h2><small>라이트하우스무브먼트</small>공동체고백</h2>
  <div class="lyric">
{CREED}
  </div>
</div></section>

<section class="call"><div class="wrap"><h2>이번 주일에 만나요.</h2><div class="row"><a class="btn" href="visit.html">처음 오신 분</a><a class="btn" href="location.html">오시는 길</a></div></div></section>
''')

# ── 처음 오신 분 ──
faq = [(esc(r.get('question') or ''), prose(r.get('answer'))) for r in rows(VISIT.get('faq'))]
qs = ''.join(f'<details{" open" if i == 0 else ""}><summary>{q}</summary><div>{a}</div></details>\n' for i, (q, a) in enumerate(faq))
go = ''.join(f'    <li><small>{i:02}</small><h3>{esc(r.get("title") or "")}</h3>{prose(r.get("text"))}</li>\n' for i, r in enumerate(rows(VISIT.get('steps')), 1))
ask = lambda text, css='btn': f'<a class="{css}" {attrs(KAKAO)}>{text}</a>' if KAKAO else ''
page('visit.html', '처음 오신 분 | AS(U)R CHURCH 애즈유아처치', '애즈유아처치에 처음 오시는 분을 위한 예배 시간, 방문 순서, 자주 묻는 질문입니다.', f'''
<section class="head dark">{pic('visit', '', '50% 62%')}<div class="wrap">
  <h1>처음이어도<br>@@L@@<em>괜찮습니다</em>@@R@@</h1>
  <p>복잡한 마음을 내려놓고 편하게 오세요. 오시기 전에 궁금하실 내용을 모았습니다.</p>
</div></section>

<section class="sec"><div class="wrap">
  <dl class="facts">
    <div><dt>언제</dt><dd>{WHEN}</dd></div>
    <div><dt>어디서</dt><dd>서초구 강남대로43길 17, 3층</dd></div>
    {f'<div><dt>문의</dt><dd><a {attrs(KAKAO)}>카카오톡 채널</a></dd></div>' if KAKAO else ''}
  </dl>
</div></section>

<section class="sec tint"><div class="wrap">
  <h2>처음 오시는 날</h2>
  <ol class="go">
{go}  </ol>
</div></section>

<section class="sec"><div class="wrap two">
  <h2>자주 묻는<br>질문</h2>
  <div class="faq">
{qs}  </div>
</div></section>

<section class="call"><div class="wrap"><h2>더 궁금한 점이 있으신가요?</h2><div class="row">{ask('카카오톡으로 물어보기')}<a class="btn" href="location.html">오시는 길</a></div></div></section>
''')

# ── 예배와 말씀 ──
page('worship.html', '예배와 말씀 | AS(U)R CHURCH 애즈유아처치', '애즈유아처치 주일예배 안내와 최근 설교입니다. ' + WHEN, f'''
<section class="head dark">{pic('worship', '', '50% 38%')}<div class="wrap">
  <h1>주일 {AMPM}<br>@@LE@@<em>{TIME}</em>@@R@@</h1>
  <p>깊은 평안을 누리는 예배, 삶의 질문에 답을 찾는 말씀으로 초대합니다.</p>
</div></section>

<section class="sec"><div class="wrap two">
  <div><h2>주일예배</h2><p class="when" style="margin-top:20px;font-weight:600">매주 {WHEN}{f', {esc(END)} 마침' if END else ''}<br>서초구 강남대로43길 17, 3층</p><a class="btn" style="margin-top:24px" href="location.html">오시는 길</a></div>
  <ol class="lines cols">
{items(WORSHIP.get('order'))}  </ol>
</div></section>

<section class="sec" style="padding-top:0"><div class="wrap two">
  <div><h2>함께 모여<br>기도합니다</h2><ul class="lines" style="margin-top:32px">{items(WORSHIP.get('meetings'))}</ul></div>
  <div class="photo">{pic('prayer', '함께 기도하는 모습')}</div>
</div></section>

<section class="sec tint" id="sermons"><div class="wrap">
  <h2>최근 @@L@@<em>말씀</em>@@R@@</h2>
  <div class="clips">{clips(3)}</div>
  <div class="under"><a class="btn fill" href="{YT}" target="_blank" rel="noopener">유튜브에서 더 보기</a></div>
</div></section>

<section class="call"><div class="wrap"><h2>함께 예배해요.</h2><div class="row"><a class="btn" href="visit.html">처음 오신 분</a></div></div></section>
''')

# ── 오시는 길 ──
page('location.html', '오시는 길 | AS(U)R CHURCH 애즈유아처치', '서울 서초구 강남대로43길 17, 3층. 애즈유아처치 오시는 길입니다.', f'''
<section class="mapbig" aria-label="교회 주변 지도">
  {svgmap(1400, 600, ROUTE)}
  <div class="pin"><span class="logo"></span></div>
  <div class="stop"><b>양재역 2번 출구<small>걸어서 약 6분</small></b></div>
  {OSM}
</section>

<section class="sec addr"><div class="wrap">
  <h1>강남대로43길 17, 3층</h1>
  <p>서울특별시 서초구, 유경빌딩 3층 · {WHEN}</p>
  {MAPS}
</div></section>

<section class="sec tint"><div class="wrap two">
  <h2>오시는 방법</h2>
  <ul class="lines cols">
{items(WAYS.get('ways'))}
  </ul>
</div></section>

<section class="call"><div class="wrap"><h2>길을 찾기 어려우신가요?</h2><div class="row">{ask('카카오톡으로 물어보기')}</div></div></section>
''')
print('홈페이지를 만들었습니다:', os.path.abspath(out))
