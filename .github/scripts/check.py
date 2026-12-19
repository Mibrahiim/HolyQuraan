"""Fail the deploy if an internal link, script version or sitemap target breaks."""
import glob, os, re, sys
os.chdir(os.path.join(os.path.dirname(__file__), '..', '..'))
errors, versions = [], set()
for f in glob.glob('**/*.html', recursive=True):
    t = open(f, encoding='utf-8', errors='ignore').read()
    stub = 'http-equiv="refresh"' in t
    if stub and 'global-nav.js' in t:
        errors.append(f'{f}: redirect stub loads global-nav.js')
    if not stub and os.path.dirname(f) == '' and not f.startswith('google'):
        if f != '404.html':  # 404 is self-contained by design
            m = re.findall(r'global-nav\.js(\?v=\d+)?', t)
            if len(m) != 1:
                errors.append(f'{f}: expected one global-nav.js tag, found {len(m)}')
            else:
                versions.add(m[0])
    for url in re.findall(r'(?:href|src)="([^"]+)"', t):
        if re.match(r'(https?:|mailto:|tel:|#|data:|javascript:)', url) or "'" in url or '+' in url:
            continue
        path = url.split('#')[0].split('?')[0]
        if not path:
            continue
        target = path.lstrip('/') if path.startswith('/') else os.path.normpath(
            os.path.join(os.path.dirname(f), path))
        if target in ('', '.') or target.endswith('/'):
            target = os.path.join(target, 'index.html')
        if not os.path.exists(target):
            errors.append(f'{f}: broken link {url}')
if len(versions) > 1:
    errors.append(f'global-nav.js versions drifted: {sorted(versions)}')
for loc in re.findall(r'<loc>https://holyquraan\.live/([^<]*)</loc>', open('sitemap.xml').read()):
    if loc and not os.path.exists(loc):
        errors.append(f'sitemap: missing {loc}')
print('\n'.join(errors) if errors else 'check ok: links, versions, sitemap')
sys.exit(1 if errors else 0)
