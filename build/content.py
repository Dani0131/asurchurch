"""관리 화면에서 저장한 글과 사진(content, photos)을 읽어 홈페이지에 맞게 바꿉니다."""
import hashlib, html, json, re, shutil
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KST = timezone(timedelta(hours=9))


def warn(text):
    print(f'::warning::{text}')


def read(name):
    return json.loads((ROOT / 'content' / f'{name}.json').read_text(encoding='utf-8-sig'))


def rows(value):
    return [r for r in (value or []) if isinstance(r, dict) and any(r.values())]


BASIC = read('basic')
AMPM, TIME, END = BASIC.get('ampm') or '오전', BASIC.get('time') or '11:30', BASIC.get('end') or ''
_h, _m = (int(x) for x in TIME.split(':'))
SPOKEN = f'{AMPM} {_h}시' + (f' {_m}분' if _m else '')
WHEN = f'주일 {AMPM} {TIME}'
esc = html.escape


def link(url):
    """홈페이지 안의 페이지나 http 주소만 연결합니다."""
    url = (url or '').strip()
    return url if re.fullmatch(r'https?://[^\s"<>]+|[a-z]+\.html(#[\w-]+)?', url) else ''


def attrs(url):
    return f'href="{esc(url)}"' + (' target="_blank" rel="noopener"' if url.startswith('http') else '')


def inline(text):
    text = text.replace('{예배 시작}', SPOKEN).replace('{예배 마침}', END)
    out, last = '', 0
    for m in re.finditer(r'\*\*(.+?)\*\*|\[([^\]]+)\]\(([^)\s]+)\)', text):
        out += esc(text[last:m.start()], quote=False)
        if m[1]:
            out += f'<strong>{esc(m[1], quote=False)}</strong>'
        else:
            u = link(m[3])
            out += f'<a {attrs(u)}>{esc(m[2], quote=False)}</a>' if u else esc(m[2], quote=False)
        last = m.end()
    return out + esc(text[last:], quote=False)


def prose(text):
    """빈 줄은 문단, 줄바꿈은 줄바꿈, '> '로 시작하면 말씀 상자(마지막 줄은 출처)."""
    out = []
    for part in re.split(r'\n[ \t]*\n', (text or '').replace('\r\n', '\n').strip()):
        lines = [x.strip() for x in part.split('\n') if x.strip()]
        if not lines:
            continue
        if all(x.startswith('>') for x in lines):
            lines = [x[1:].strip() for x in lines]
            cite = f'<cite>{inline(lines.pop())}</cite>' if len(lines) > 1 else ''
            out.append(f'<blockquote><p>{"<br>".join(map(inline, lines))}</p>{cite}</blockquote>')
        else:
            out.append(f'<p>{"<br>".join(map(inline, lines))}</p>')
    return '\n'.join(out)


class Photos:
    """올린 사진을 홈페이지용으로 줄입니다. 촬영 위치 같은 정보도 함께 지워집니다."""
    def __init__(self, out):
        self.out, self.used = Path(out) / 'images', {}

    def __call__(self, value, wide=1800):
        name = str(value or '').strip().lstrip('/')
        if not name:
            return ''
        src = (ROOT / name).resolve()
        if (ROOT / 'photos').resolve() not in src.parents or not src.is_file():
            warn(f'사진을 찾지 못해 비워 두었습니다: {name}')
            return ''
        if src not in self.used:
            from PIL import Image, ImageOps
            to = f'photo-{hashlib.sha1(src.read_bytes()).hexdigest()[:12]}.jpg'
            try:
                with Image.open(src) as im:
                    small = src.suffix.lower() in ('.jpg', '.jpeg') and max(im.size) <= wide and not im.getexif()
                    if small:
                        shutil.copyfile(src, self.out / to)
                    else:
                        im = ImageOps.exif_transpose(im)
                        if im.mode in ('RGBA', 'LA', 'P'):
                            im = im.convert('RGBA')
                            im = Image.alpha_composite(Image.new('RGBA', im.size, 'white'), im)
                        im = im.convert('RGB')
                        im.thumbnail((wide, wide))
                        im.save(self.out / to, 'JPEG', quality=84, optimize=True, progressive=True)
            except (OSError, ValueError) as e:
                warn(f'사진을 열지 못해 비워 두었습니다: {name} ({e})')
                return ''
            self.used[src] = f'images/{to}'
        return self.used[src]


def day(text):
    try:
        return date.fromisoformat(str(text or '')[:10])
    except ValueError:
        return None


def news(photo, today=None, limit=6):
    today, found = today or datetime.now(KST).date(), []
    for path in sorted((ROOT / 'content' / 'news').glob('*.json')):
        try:
            n = json.loads(path.read_text(encoding='utf-8-sig'))
        except ValueError:
            warn(f'소식을 읽지 못해 건너뜁니다: {path.name}')
            continue
        until = day(n.get('until'))
        if n.get('hide') or not (n.get('title') or '').strip() or (until and until < today):
            continue
        found.append((bool(n.get('pin')), day(n.get('date')) or date.min, path.name, n))
    out = ''
    for pin, when, _, n in sorted(found, key=lambda x: x[:3], reverse=True)[:limit]:
        img = photo(n.get('photo'), 1200)
        small = ' · '.join(filter(None, [esc(n.get('kind') or ''), '' if pin or when == date.min else f'{when.year}. {when.month}. {when.day}.']))
        u = link(n.get('link'))
        more = f'<p class="go-link"><a {attrs(u)}>{esc(n.get("link_text") or "자세히 보기")}</a></p>' if u else ''
        body = f'<small>{small}</small><h3>{esc(n["title"].strip())}</h3>{prose(n.get("body"))}{more}'
        out += f'<li><div class="photo"><img src="{img}" alt=""></div><div>{body}</div></li>' if img else f'<li class="plain"><div>{body}</div></li>'
    return out


def saved(name):
    path = ROOT / 'data' / f'{name}.json'
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return []
