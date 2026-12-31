"""使用 Python 标准库从本地模板和词条生成所有语言的独立页面。"""
from pathlib import Path
import json
import re
from html import escape

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / 'tools/config.json').read_text())
LANGS = CONFIG['languages']
DEFAULT = CONFIG['default']
BASE = '/' + CONFIG['site'] + '/'
ORIGIN = 'https://tylergowork.github.io'
MAIL = '<a href="mailto:2018wpw@gmail.com">2018wpw@gmail.com</a>'
POLICY = 'https://developer.chrome.com/docs/webstore/program-policies/policies#limited-use'


def route(lang, page=''):
    """保留旧网址，包括简体中文的 /zh/ 路径。"""
    slug = {'zh-CN': 'zh', 'zh-TW': 'zh-tw', 'pt-BR': 'pt-br'}.get(lang, lang)
    return BASE + ('' if lang == DEFAULT else slug + '/') + (page + '/' if page else '')


def link(url, label, attrs=''):
    return f'<a href="{url}"{attrs}>{label}</a>'


def selector(lang, page, t):
    items = []
    for code, name in LANGS.items():
        current = ' aria-current="true"' if code == lang else ''
        items.append(link(route(code, page), name, f' lang="{code}" hreflang="{code}"{current}'))
    globe = '<svg aria-hidden="true" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><circle cx="12" cy="12" r="9.6"/><ellipse cx="12" cy="12" rx="4.3" ry="9.6"/><path d="M3 12h18"/></svg>'
    return f'''<details class="locale"><summary aria-label="{t['language']} · {LANGS[lang]}">{globe}<span>{LANGS[lang]}</span></summary>
<div>{''.join(items)}</div></details>'''


def metadata(lang, page):
    links = [f'<link rel="alternate" hreflang="{code}" href="{ORIGIN}{route(code,page)}">' for code in LANGS]
    links.append(f'<link rel="alternate" hreflang="x-default" href="{ORIGIN}{route(DEFAULT,page)}">')
    links.append(f'<link rel="stylesheet" href="{BASE}locale.css">')
    links.append(f'<script src="{BASE}locale.js" data-base="{BASE}" data-default="{DEFAULT}"></script>')
    return '\n'.join(links)


def cards(t, entries):
    return '<div class="tiles">' + ''.join(
        f'<article><span>0{i}</span><h2>{t[a]}</h2><p>{t[b]}</p></article>'
        for i, (a, b) in enumerate(entries, 1)) + '</div>'


def article(title, sections, extra=''):
    items = ''.join(f'<section id="{key}"><h2>{heading}</h2><p>{text}</p></section>'
                    for key, heading, text in sections)
    return f'<main class="reading"><h1>{title}</h1>{items}{extra}</main>'


def faq(t, questions):
    items = ''.join(f'<details><summary>{t[q]}</summary><p>{t[a]}</p></details>' for q, a in questions)
    return f'<section id="faq" class="questions-list"><h2>{t["faq"]}</h2>{items}</section>'


def layout(lang, page, t):
    home = route(lang)
    def url(p):
        return route(lang,p)
    selected = page or "home"
    nav = ''.join(link(url(p), t[labels[p]], ' aria-current="page"' if page == p else '') for p in menu)
    footer = ''.join(link(url(p),t[labels[p]]) for p in CONFIG['pages'] if p)
    brand = link(home, f'<img width="35" height="35" src="{BASE}assets/{icon}" alt="">{product}', ' class="wordmark"')
    title = product + ' · ' + t[labels[selected]]
    desc = t[intro] if not page else title + ' · ' + t[intro]
    body = content(lang,page,t,url)
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{ORIGIN}{url(page)}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{ORIGIN}{BASE}assets/{image}">
<meta property="og:url" content="{ORIGIN}{url(page)}">
<link rel="icon" href="{BASE}assets/{icon}">
<link rel="stylesheet" href="{BASE}{css}">
{scripts}
</head>
<body class="translated" id="top">
<header class="topline wrap">{brand}<nav>{nav}</nav>@@switch@@</header>
{body}
<footer class="bottomline wrap">{brand}{footer}{MAIL}</footer>
</body>
</html>'''


def build():
    """检查词条并构建各语言页面及站点地图。"""
    sitemap = []
    reference = json.loads((ROOT/'locales/en.json').read_text())
    for lang in LANGS:
        path = ROOT/'locales'/(lang+'.json')
        data = json.loads(path.read_text())
        missing = [k for k in reference if not data.get(k, '').strip()]
        if missing:
            raise ValueError(f'{path.name} 缺少翻译，请补齐 {missing}')
        t = {k: escape(v) for k,v in data.items()}
        for page in CONFIG['pages']:
            if lang in CONFIG['native']:
                html = (ROOT/'templates'/f'{lang}-{page or "home"}.html.in').read_text()
            else:
                html = layout(lang,page,t)
            if html.count('@@switch@@') != 1:
                raise ValueError(f'{lang}/{page} 模板需保留一个语言菜单占位符')
            html = html.replace('@@switch@@',selector(lang,page,t)).replace('</head>',metadata(lang,page)+'\n</head>')
            dest = ROOT/route(lang,page)[len(BASE):]/'index.html'
            dest.parent.mkdir(exist_ok=True,parents=True)
            dest.write_text(html.rstrip()+'\n')
            sitemap.append(f'  <url><loc>{ORIGIN}{route(lang,page)}</loc></url>')
    (ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+'\n'.join(sitemap)+'\n</urlset>\n')
product, icon, image, css = 'LumaSave','icon.svg','lake.jpg','style.css'
scripts = '<script defer src="/qingcun/site.js?v=13"></script>'
intro = 'lumaIntro'
labels = {'home':'lumaHero', '':'home', 'help':'help','privacy':'privacy','terms':'terms','licenses':'licenses','changelog':'changelog'}
menu = ['', 'help','changelog','privacy']


def content(lang,page,t,url):
    original = link(route('zh-CN',page),t['original']+' · 简体中文 →')
    if page == 'privacy':
        return article(t['privacy'],[
            ('about','LumaSave · 1.6.1',t['device']),
            ('scope',t['permissions'],t['consent']),
            ('network','HTTPS · CDN',t['network']),
            ('storage',t['local'],t['cache']),
            ('controls',t['settings'],t['revoke']),
            ('website','GitHub Pages',t['web']),
            ('use','Google',link(POLICY,'Chrome Web Store · Limited Use ↗')),
            ('contact',t['contact'],t['email']+' '+MAIL),
        ],original)
    if page == 'terms':
        return article(t['terms'],[
            ('scope','LumaSave',t['free']),
            ('rights',t['can'],t['rights']),
            ('limits',t['terms'],t['rules']),
            ('files',t['local'],t['cache']),
            ('ip',t['licenses'],t['components']+' '+link(url('licenses'),t['licenses'])),
            ('feedback',t['contact'],t['email']+' '+MAIL),
        ],original)
    if page == 'help':
        return article(t['help'],[
            ('install',t['start'],t['status']+' '+link(url('')+'#demo',t['play']+' →')),
            ('save',t['download'],t['scan']+' '+t['rights']),
            ('resume',t['mp4'],t['mp4Info']+' '+t['tabInfo']),
            ('merge',t['merge'],t['mergeInfo']),
            ('record',t['live'],t['direct']),
            ('support',t['permissions'],t['revoke']+' '+MAIL),
        ],original)
    if page == 'changelog':
        return article(t['changelog'], [
            ('v161','1.6.1 · '+t['privacyChanges'],t['revoke']+' '+t['direct']),
            ('v160','1.6.0 · '+t['merge'],t['mergeInfo']),
            ('v151','1.5.1 · '+t['permissions'],t['cache']),
            ('v150','1.5.0 · '+t['pauseResume'],t['mp4Info']),
            ('v140','1.4.0 · '+t['live'],t['device']),
        ], original)
    if page == 'licenses':
        files = BASE+'licenses/'
        ffmpeg = link(files+'qingcun-libav-source-1.6.0.zip', t['source']+' ↓ · ZIP',' download')
        bunny = link(files+'mediabunny-1.66.8.tgz', t['source']+' ↓ · TGZ',' download')
        return article(t['licenses'],[
            ('libav','FFmpeg 9.0.2 · © FFmpeg developers',t['components']+'<br>LibAV 1.6.0 / 1.6.1 · remux.c · '+link(files+'LGPL-2.1.txt','LGPL-2.1-or-later')+' · '+ffmpeg+'<br>SHA-256 <code>6340caeba8ad70e394fece8b3f5ead41229b158c6d5a1dbe89d543d438c865b3</code>'),
            ('mediabunny','Mediabunny 1.66.8 · © Vanilagy',link(files+'MPL-2.0.txt','MPL-2.0')+' · '+bunny+' · package/src<br>SHA-256 <code>250b5175d647f969745d4eab351d39a3a0bd2039eac1c0444ebe87e4d301b2c2</code>'),
            ('emscripten','Emscripten 4.0.23',link(files+'EMSCRIPTEN-LICENSE.txt','MIT / University of Illinois NCSA')+' · '+link(files+'EMSCRIPTEN-AUTHORS.txt','© Emscripten')+' · '+link('https://github.com/emscripten-core/emscripten/tree/4.0.23',t['source'])),
            ('support',t['contact'],MAIL)
        ], original)
    player = (ROOT/'templates/player.html.in').read_text().format_map(t)
    return f'''<main><section class="hero"><div class="wrap hero-grid">
<div class="hero-copy"><div class="tag">Chrome　·　v1.6.1</div><h1>{t['lumaHero']}</h1><p>{t['lumaIntro']}</p>
<div class="buttons"><a class="button" href="{url('help')}#install">{t['start']} →</a>
<a id="playLink" class="button alt" href="/qingcun/assets/pine-lake.mp4" data-pause="{t['pause']}"><svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><path d="M7 4v16l13-8Z"/></svg><span>{t['play']}</span></a></div>
<div class="benefits">{t['free']}</div></div>{player}</div></section>
<div class="wrap" id="features">{cards(t,[('mp4','mp4Info'),('merge','mergeInfo'),('local','device')])}</div>
{faq(t,[('start','status'),('can','rights'),('tab','tabInfo')])}</main>'''


if __name__ == '__main__':
    build()
