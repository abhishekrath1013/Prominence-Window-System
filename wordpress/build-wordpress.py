# -*- coding: utf-8 -*-
"""
Builds the WordPress version of the homepage from the live site files.
Run it again after any change to the homepage:   python wordpress/build-wordpress.py

Output (all inside wordpress/):
  prominance-home.html   paste this into a WPBakery "Raw HTML" element
  preview.html           the same page, for checking on your computer
  images/                upload these to the folder in IMAGE_URL below
"""
import base64, io, json, os, re, shutil, html as H

# ---------------------------------------------------------------- settings
HERO_ONLY = True       # True: the WordPress page is the first screen (hero) alone. False: menu, every section and footer.
IMAGE_URL = 'https://prominance.com/wp-content/uploads/2026/11/'   # where the images live on the WordPress site
ALWAYS_UPLOAD = ['assets/hero/logo.png']           # needed as a real file too (company logo in the search-engine data)
LOGO_URL = IMAGE_URL + 'pws-hero-logo.png'
PAGE_LINKS = {'about.html': '/about-prominance/', 'products.html': '/upvc-windows/'}   # existing pages on prominance.com
WHY_PAGE = '/about-prominance/why-choose-prominance-upvc/'      # menu "Why us"
CONTACT_PAGE = '/prominance-contact-us/'                        # menu "Get a Free Quote" and footer "Contact us"
FOOTER_LINKS = {'Downloads': '/prominance-upvc-windows-downloads/',
                'Privacy &amp; Cookies Policy': '/privacy-cookies-policy/',
                'Terms &amp; Conditions': '/terms-conditions/'}
SIDE_PAGES = {                                     # where the two sides of the first screen lead ON WORDPRESS
    'https://prominence-upvc-windows.vercel.app/': 'https://prominance.com/upvc-windows/',
    'https://prominence-aluminium-website.vercel.app/': 'https://uniframe.com/',
}
INLINE_LIMIT = 25 * 1024                           # SVGs and images smaller than this are built into the HTML

OUT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(OUT)
ROOT = '#pws-root:not(#_):not(#_)'    # the :not() parts only make our rules stronger than the theme's


def read(rel):
    return io.open(os.path.join(SITE, rel), encoding='utf-8').read()


def write(name, text):
    with io.open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def must_replace(text, old, new, count=None):
    found = text.count(old)
    assert found and (count is None or found == count), 'expected %r (found %d)' % (old[:70], found)
    return text.replace(old, new)


# ---------------------------------------------------------------- CSS: keep our styles and the theme's apart
def split_selectors(text):
    parts, depth, cur = [], 0, ''
    for ch in text:
        depth += ch in '(['
        depth -= ch in ')]'
        if ch == ',' and not depth:
            parts.append(cur)
            cur = ''
        else:
            cur += ch
    return [p.strip() for p in parts + [cur] if p.strip()]


def scope_one(sel, body):
    """Put one selector inside #pws-root. Every selector gains one id, so their order of strength is unchanged."""
    if 'hero-only' in sel:
        return []
    if sel == 'html':
        return [] if 'background' in body else ['html']
    if sel.startswith(('.lenis', 'html.lenis')) or sel in ('html.has-pcur', 'html.has-pcur *'):
        return [sel]
    if sel in (':root', 'body'):
        return [ROOT]
    if sel.startswith('body > '):
        return [ROOT + ' > ' + sel[7:]]
    for prefix in ('html.intro ', 'html.has-pcur '):
        if sel.startswith(prefix):
            return [prefix + ROOT + ' ' + sel[len(prefix):]]
    if sel.startswith('.home '):
        return [ROOT + '.home ' + sel[6:]]
    assert not re.match(r'(html|body)\b', sel), 'unhandled selector: ' + sel
    if sel in ('*', '*::before', '*::after'):
        return [ROOT + sel[1:], ROOT + ' ' + sel]
    return [ROOT + ' ' + sel]


# The EasyWeb theme forces its own font on every paragraph and heading with !important. Wherever our rules set a
# font on a paragraph or heading, they therefore have to be !important too.
TEXT_TAGS = ('p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6')
TEXT_CLASSES = set()          # class names used on paragraphs and headings, filled in from the page
FONT_PROPS = ('font', 'font-family', 'font-size', 'font-weight', 'line-height')


def targets_text(sel):
    last = re.split(r'\s*[>+~]\s*|\s+', re.sub(r'::?[\w-]+(\([^)]*\))?', '', sel).strip())[-1]
    tag = re.match(r'[a-z][a-z0-9]*', last)
    return bool(tag and tag.group(0) in TEXT_TAGS) or bool(TEXT_CLASSES.intersection(re.findall(r'\.([\w-]+)', last)))


def force_fonts(body):
    return re.sub(r'(?<![\w-])(%s)(\s*:\s*)([^;]+?)(?=\s*(;|$))' % '|'.join(FONT_PROPS),
                  lambda m: m.group(0) if '!important' in m.group(3) else m.group(0) + ' !important', body.strip())


def scope_css(css):
    out, i, n = [], 0, len(css)
    while i < n:
        j, quote, depth = i, '', 0
        while j < n:                                   # find the end of the selector / at-rule header
            c = css[j]
            if quote:
                quote = '' if c == quote else quote
            elif c in '"\'':
                quote = c
            elif c == '(':
                depth += 1
            elif c == ')':
                depth -= 1
            elif c in '{;' and not depth:
                break
            j += 1
        head = css[i:j].strip()
        if j >= n:
            break
        if css[j] == ';':
            out.append(head + ';')
            i = j + 1
            continue
        k, level, quote = j + 1, 1, ''
        while level:                                   # find the matching closing brace
            c = css[k]
            if quote:
                quote = '' if c == quote else quote
            elif c in '"\'':
                quote = c
            elif c == '{':
                level += 1
            elif c == '}':
                level -= 1
            k += 1
        body = css[j + 1:k - 1]
        if head.startswith(('@media', '@supports')):
            out.append(head + ' {\n' + scope_css(body) + '\n}')
        elif head.startswith('@'):
            out.append(head + ' {' + body + '}')
        else:
            sels = [s for sel in split_selectors(head) for s in scope_one(sel, body)]
            if sels:
                if split_selectors(head) == ['body']:  # "hidden" on a wrapper would stop the pinned hero
                    body = body.replace('overflow-x: hidden', 'overflow-x: clip')
                if any(targets_text(sel) for sel in split_selectors(head)):
                    body = force_fonts(body)
                out.append(', '.join(sels) + ' { ' + ' '.join(body.split()) + ' }')
        i = k
    return '\n'.join(out)


BASELINE_CSS = """/* wipe the theme's styling inside the page, back to plain browser defaults; our own rules follow */
#pws-root :where(*:not(svg, svg *, img)) { all: revert; }
#pws-root [hidden] { display: none !important; }
#pws-root :where(p, h1, h2, h3, h4, h5, h6) { font-family: inherit !important; }
#pws-root :where(p) { font-size: inherit !important; }
#pws-root :where(h4) { font-size: inherit !important; line-height: inherit !important; }
#pws-root :where(img) { margin: 0; padding: 0; border: 0; border-radius: 0; box-shadow: none; vertical-align: baseline; }
#pws-root { display: block; position: relative; box-sizing: border-box; max-width: none !important; margin: 0 !important; padding: 0 !important;
  text-align: start; font-size: 16px; font-weight: 400; font-style: normal; line-height: normal; letter-spacing: normal; word-spacing: normal; text-transform: none; }
"""
WORDPRESS_CSS = """/* WPBakery: no spacing from the row, column or Raw HTML wrappers around the page */
.vc_row:has(#pws-root) { margin-top: 0 !important; margin-bottom: 0 !important; padding-top: 0 !important; padding-bottom: 0 !important; }
.vc_column-inner:has(#pws-root) { padding: 0 !important; }
.wpb_content_element:has(#pws-root) { margin: 0 !important; }
/* EasyWeb theme: "overflow: hidden" on these wrappers stops the first screen and "Why us" staying pinned */
body:has(#pws-root) { overflow: visible !important; overflow-x: clip !important; }
#wrap:has(#pws-root) { overflow: visible !important; }
/* EasyWeb theme: its row has a slide-in animation and space underneath */
.wpb_row:has(#pws-root) { animation: none !important; transform: none !important; opacity: 1 !important; margin: 0 !important; padding: 0 !important; }
/* keep the hover hint clear of the chat button */
body:has(.promi-floating-widget) ROOT .hero__hint { right: max(calc(var(--k) * 51px), 110px); }
/* phones: keep the uPVC / Both / Aluminium buttons and the footer above the Call / Enquire bar (--pws-bar is its height) */
@media (max-width: 900px), (max-aspect-ratio: 9/10) {
ROOT .hcard, ROOT [data-state="alu"] .hcard, ROOT [data-state="upvc"] .hcard { bottom: calc(62px + var(--pws-bar, 0px)); }
ROOT .hero__switch { bottom: calc(12px + var(--pws-bar, 0px)); }
}
ROOT .footer { padding-bottom: var(--pws-bar, 0px); }
/* keep the menu below the WordPress toolbar when you are logged in */
body.admin-bar ROOT .nav { top: 32px; }
@media (max-width: 782px) { body.admin-bar ROOT .nav { top: 46px; } }
"""

# ---------------------------------------------------------------- page pieces
index = read('index.html')
markup = index[index.index('>', index.index('<body')) + 1:index.index('<script src=')].strip('\n')
font_links = [l.strip() for l in index.splitlines() if 'fonts.g' in l and '<link' in l]
title = re.search(r'<title>(.*?)</title>', index).group(1)
description = re.search(r'<meta name="description" content="(.*?)">', index).group(1)

for classes in re.findall(r'<(?:p|h[1-6])\b[^>]*?\sclass="([^"]+)"', markup):
    TEXT_CLASSES.update(classes.split())
css = '\n'.join(read(f) for f in ('css/styles.css', 'css/hero.css', 'css/navmenu.css', 'css/cursor.css'))
css = (BASELINE_CSS.replace('#pws-root', ROOT) + scope_css(re.sub(r'/\*.*?\*/', '', css, flags=re.S)) + '\n'
       + WORDPRESS_CSS.replace('ROOT', ROOT))

main_js, menu_js, cursor_js = read('js/main.js'), read('js/navmenu.js'), read('js/cursor.js')

# the smooth-scroll add-on (Lenis) is left out here: it takes over the mouse wheel, and when it misjudges the page
# height (for example when this file is opened on its own) the page cannot be scrolled at all
start = main_js.index('  var lenis = null;')
end = main_js.index('  /* ------------------------------------------------- NAVBAR', start)
assert 'new Lenis(' in main_js[start:end] and main_js.count('lenis.') == main_js[start:end].count('lenis.'), 'smooth-scroll block changed in js/main.js'
main_js = main_js[:start] + main_js[end:]

# six small icons are built by name in the script: list them one by one so they can be built in
main_js = must_replace(main_js, "'<img src=\"assets/icons/acc-' + (n + 1) + '.png\" alt=\"\">'", "'<img src=\"' + ACC_ICONS[n] + '\" alt=\"\">'", 1)
main_js = must_replace(main_js, '  ITEMS.forEach(function (it, n) {',
                       '  var ACC_ICONS = [%s];\n  ITEMS.forEach(function (it, n) {' % ', '.join("'assets/icons/acc-%d.png'" % i for i in range(1, 7)), 1)
main_js = must_replace(main_js, "return s.img || 'assets/sections/slide-' + (i + 1) + '.png';", 'return s.img;', 1)

# the form has nowhere to send to yet, so it must not tell visitors that someone will call them
main_js = must_replace(main_js, """    // TODO: POST to your CRM / form endpoint
    document.getElementById('lead-ok').hidden = false;
    form.reset();
""", """    // NOT CONNECTED YET: nothing is sent. Connect this to your form service or CRM, then show a thank-you message.
    var msg = document.getElementById('lead-ok');
    msg.textContent = 'Online requests are not available yet. Please call us on 1800 833 4500.';
    msg.hidden = false;
""", 1)

cursor_js = must_replace(cursor_js, "'<img src=\"' + base + 'assets/prominance-a-mark.png\"", "'<img src=\"assets/prominance-a-mark.png\"", 1)
cursor_js = must_replace(cursor_js, 'document.body.appendChild(el);', "(document.getElementById('pws-root') || document.body).appendChild(el);", 1)

# the theme uses the name "nav" for its own menu (spacing, and possibly scripts), so ours gets another one
markup = must_replace(markup, 'id="nav"', 'id="pws-nav"', 1)
main_js = must_replace(main_js, "getElementById('nav')", "getElementById('pws-nav')", 1)
main_js = must_replace(main_js, """'#nav a[href="#why"], #nav a[href="#contact"]'""", """'#pws-nav a[href="#why"], #pws-nav a[href="#contact"]'""", 1)
menu_js = must_replace(menu_js, "getElementById('nav')", "getElementById('pws-nav')", 1)

# the website and the WordPress page lead to different uPVC / Aluminium sites
for site, wordpress in SIDE_PAGES.items():
    markup = must_replace(markup, 'href="%s"' % site, 'href="%s"' % wordpress, 2)
    main_js = must_replace(main_js, "'%s'" % site, "'%s'" % wordpress, 1)

# until the colour-graded factory photo is uploaded, the page shows the ungraded one that is already on the site
markup = must_replace(markup, '<img src="assets/factory-campus.jpg"',
                      '<img src="assets/factory-campus.jpg" onerror="this.onerror=null;this.src=\'%spws-factory.jpeg\'"' % IMAGE_URL, 1)

# footer links that have no page in this project but do exist on prominance.com
for label, address in FOOTER_LINKS.items():
    markup = must_replace(markup, '<a href="#top">%s</a>' % label, '<a href="%s">%s</a>' % (address, label), 1)

# links to the other pages
for old, new in PAGE_LINKS.items():
    markup = markup.replace('href="%s' % old, 'href="%s' % new)
    main_js = main_js.replace("'%s" % old, "'%s" % new)
    menu_js = menu_js.replace("'%s" % old, "'%s" % new)

# on WordPress the menus lead to the existing site pages, not to sections further down this page
markup = must_replace(markup, '<a href="#why">', '<a href="%s">' % WHY_PAGE, 1)
markup = must_replace(markup, '<a class="btn-outline" href="#contact">', '<a class="btn-outline" href="%s">' % CONTACT_PAGE, 1)
markup = must_replace(markup, '<li><a href="#contact">Contact us</a></li>', '<li><a href="%s">Contact us</a></li>' % CONTACT_PAGE, 1)
menu_js = must_replace(menu_js, "fullHome ? '#why' : p + '%s#why'" % PAGE_LINKS['about.html'], "'%s'" % WHY_PAGE, 1)
menu_js = must_replace(menu_js, "(heroOnly ? '%s#contact' : (p ? p + 'index.html#contact' : '#contact'))" % PAGE_LINKS['about.html'], "'%s'" % CONTACT_PAGE, 1)

# search-engine data: addresses relative to the WordPress site; the FAQ is read from the page itself
data = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', index, re.S).group(1))
for node in data['@graph']:
    if node['@type'] == 'Organization':
        node.update({'@id': '/#org', 'url': '/', 'logo': LOGO_URL})
    elif node['@type'] == 'WebSite':
        node.update({'@id': '/#site', 'url': '/', 'publisher': {'@id': '/#org'}})
    elif node['@type'] == 'FAQPage':
        node['mainEntity'] = [{'@type': 'Question', 'name': H.unescape(q), 'acceptedAnswer': {'@type': 'Answer', 'text': H.unescape(a)}}
                              for q, a in re.findall(r'class="faq__q"[^>]*><span>(.*?)</span>.*?<div class="faq__a"><div><p>(.*?)</p>', markup, re.S)]

FIT_JS = """// Stretch the page to the full browser width, even if the theme puts it in a narrow column.
// WPBakery's "stretch row" moves the row after the page has loaded, so the position is checked again whenever
// a wrapper around the page changes. It only moves the page when the page is actually out of place.
(function () {
  var root = document.getElementById('pws-root');
  // height of the theme's Call / Enquire bar, when it is showing at the bottom of the screen
  var barHeight = 0;
  function measureBar() {
    var bar = document.querySelector('.promi-bottom-bar');
    var height = bar && getComputedStyle(bar).display !== 'none' ? bar.offsetHeight : 0;
    if (height === barHeight) return;
    barHeight = height;
    root.style.setProperty('--pws-bar', height + 'px');
    window.dispatchEvent(new Event('resize'));
  }
  function fit() {
    measureBar();
    var width = document.documentElement.clientWidth, box = root.getBoundingClientRect(), left = box.left + window.scrollX;
    if (Math.abs(left) < 0.5 && Math.abs(box.width - width) < 0.5) return;
    var margin = parseFloat(root.style.marginLeft) || 0;
    root.style.setProperty('width', width + 'px', 'important');
    root.style.setProperty('margin-left', (margin - left) + 'px', 'important');
  }
  fit();
  ['resize', 'load'].forEach(function (name) { window.addEventListener(name, function () { fit(); requestAnimationFrame(fit); }); });
  document.addEventListener('DOMContentLoaded', fit);
  var watcher = window.MutationObserver && new MutationObserver(fit);
  var sizes = window.ResizeObserver && new ResizeObserver(fit);
  for (var el = root.parentElement; el && el !== document.documentElement; el = el.parentElement) {
    if (watcher) watcher.observe(el, { attributes: true, attributeFilter: ['style', 'class'] });
    if (sizes) sizes.observe(el);
  }
  [300, 1000, 2500].forEach(function (wait) { setTimeout(fit, wait); });
})();"""

main_js = must_replace(main_js, '(h - 73 - 62 - 28) / 632', "(h - 73 - 62 - 28 - (parseFloat(document.getElementById('pws-root').style.getPropertyValue('--pws-bar')) || 0)) / 632", 1)

# the hero and the contact block re-measure when the page's own width changes, not only the browser's
main_js = must_replace(main_js, 'if (window.ResizeObserver) new ResizeObserver(layout).observe(document.body);',
                       "if (window.ResizeObserver) { var ro = new ResizeObserver(layout); ro.observe(document.body); ro.observe(hero.parentElement); }", 1)
main_js = must_replace(main_js, 'if (window.ResizeObserver) new ResizeObserver(scaleCta).observe(document.body);',
                       "if (window.ResizeObserver) { var roCta = new ResizeObserver(scaleCta); roCta.observe(document.body); roCta.observe(cta); }", 1)


def script(code):
    assert '</script' not in code.lower()
    return '<script>\n' + code.strip() + '\n</script>'


def page_block(markup, css, data, scripts):
    return '\n'.join(
        ['<!-- Prominance Window Systems - homepage. Generated by wordpress/build-wordpress.py: edit the site files and rebuild. -->']
        + font_links
        + ['<link rel="preload" as="image" href="assets/hero2/bg-home.jpg">',
           '<link rel="preload" as="image" href="assets/hero2/srk-open.webp">',
           '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + '</script>',
           '<style>\n' + css + '</style>',
           script("document.documentElement.classList.add('intro');"),
           '<div id="pws-root" class="home alignfull">', markup, '</div>']
        + [script(code) for code in scripts]) + '\n'


full_block = page_block(markup, css, data, [FIT_JS, main_js, menu_js, cursor_js])
block = full_block

# ---------------------------------------------------------------- hero only
HERO_LOGO = ('<a class="pws-logo" href="#top" data-go="home" aria-label="Prominance Window Systems — home">'
             '<img src="assets/hero/logo.png" alt="Prominance Window Systems" width="166" height="31"></a>')
HERO_CSS = """
/* the first screen alone: no menu bar, only the logo, in the white strip above the picture */
ROOT { background: #fff; }
ROOT .pws-logo { position: absolute; z-index: 36; left: 50%; top: calc(var(--k, 1) * 24px); width: calc(var(--k, 1) * 166px); height: calc(var(--k, 1) * 31px); transform: translateX(-50%); display: block; }
ROOT .pws-logo img { display: block; width: 100%; height: 100%; max-width: none; object-fit: contain; }
@media (max-width: 900px), (max-aspect-ratio: 9/10) {
ROOT .pws-logo { top: calc(var(--nav-h) / 2); width: 150px; height: 29px; transform: translate(-50%, -50%); }
}
html.intro ROOT .pws-logo { animation: intro-fade .7s .8s ease backwards; }
"""
if HERO_ONLY:
    start = markup.index('<section class="hero"')
    end = markup.index('</section>', start) + len('</section>')
    assert markup[start:end].count('<section') == 1, 'the hero now contains another section'
    section = markup[start:end]
    opening = section.index('>') + 1
    hero_markup = '  <main id="top">\n    ' + section[:opening] + '\n      ' + HERO_LOGO + section[opening:] + '\n  </main>'
    # keep the hero's own script; everything from the menu bar downwards belongs to parts that are not on this page
    hero_js = main_js[:main_js.index('  /* ------------------------------------------------- NAVBAR')].rstrip() + '\n})();\n'
    hero_js = must_replace(hero_js, "var heroOnly = document.body.classList.contains('hero-only');", 'var heroOnly = true;', 1)
    start = hero_js.index("  document.querySelector('.nav__logo')")
    hero_js = hero_js[:start] + hero_js[hero_js.index('  // Touch: tap the outer thirds', start):]
    hero_data = dict(data, **{'@graph': [node for node in data['@graph'] if node['@type'] != 'FAQPage']})   # no questions here
    block = page_block(hero_markup, css + HERO_CSS.replace('ROOT', ROOT), hero_data, [FIT_JS, hero_js, cursor_js])

# ---------------------------------------------------------------- images
images_dir = os.path.join(OUT, 'images')
os.makedirs(images_dir, exist_ok=True)
made_list = os.path.join(images_dir, 'made-by-build.txt')
if os.path.exists(made_list):                      # clear only what the last build made; files you put here stay
    for name in io.open(made_list, encoding='utf-8').read().split():
        if os.path.isfile(os.path.join(images_dir, name)):
            os.remove(os.path.join(images_dir, name))
MIME = {'.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp'}
inline, external = {}, {}
# the folder keeps the photos of the whole page, so switching HERO_ONLY off needs nothing new
for rel in sorted(set(re.findall(r'assets/[A-Za-z0-9_./-]+\.(?:svg|png|jpe?g|webp)', full_block))):
    path = os.path.join(SITE, rel)
    ext = os.path.splitext(rel)[1].lower()
    if ext == '.svg' or os.path.getsize(path) <= INLINE_LIMIT:
        with open(path, 'rb') as f:
            inline[rel] = 'data:%s;base64,%s' % (MIME[ext], base64.b64encode(f.read()).decode('ascii'))
    else:
        external[rel] = 'pws-' + rel[len('assets/'):].replace('/', '-')   # flat, unique names for uploading
        shutil.copyfile(path, os.path.join(images_dir, external[rel]))
made = set(external.values())
for rel in ALWAYS_UPLOAD:
    name = 'pws-' + rel[len('assets/'):].replace('/', '-')
    shutil.copyfile(os.path.join(SITE, rel), os.path.join(images_dir, name))
    made.add(name)
with io.open(made_list, 'w', encoding='utf-8') as f:
    f.write(''.join(name + chr(10) for name in sorted(made)))


def with_images(text, base):
    for rel in sorted(list(inline) + list(external), key=len, reverse=True):
        if rel in inline:
            text = text.replace(rel, inline[rel])
        else:
            text = text.replace(rel, base + external[rel])
    assert not re.search(r'["\'(]assets/', text), 'an image path was not converted'
    return text


write('prominance-home.html', with_images(block, IMAGE_URL))
preview = with_images(block, 'images/').replace(LOGO_URL, 'images/pws-hero-logo.png')
write('preview.html', '<!DOCTYPE html>\n<html lang="en-IN">\n<head>\n<meta charset="utf-8">\n'
      '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
      '<title>%s</title>\n<meta name="description" content="%s">\n'
      '<style>body { margin: 0; }</style>\n</head>\n<body>\n%s</body>\n</html>\n' % (title, description, preview))

size = os.path.getsize(os.path.join(OUT, 'prominance-home.html'))
print('prominance-home.html  %.0f KB' % (size / 1024))
names = sorted(made)
print('images/               %d files, %.1f MB' % (len(names), sum(os.path.getsize(os.path.join(images_dir, f)) for f in names) / 1048576))
print('built into the HTML   %d small files' % len(inline))
print('the page loads        %s' % ', '.join(sorted(set(re.findall(r'pws-[A-Za-z0-9_-]+\.(?:png|jpe?g|webp)', with_images(block, IMAGE_URL))))))
