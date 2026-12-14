"""Render the general résumé and interchangeable profiles from the shared HTML."""
import html
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BASE = ROOT / 'CV_Adam_Zborovsky.html'
STYLE = re.compile(r'<style>.*?</style>', re.S)
PROJECTS = ('VAM Store', 'Layover', 'Orpheus')


def swap_block(source, pattern, replacement):
    result, count = re.subn(pattern, lambda _: replacement, source, flags=re.S)
    if count != 1:
        raise ValueError(f'Expected exactly one matching block: {pattern}')
    return result


def variant(source, profile, css):
    esc = html.escape
    skills = '\n'.join(f'<div class="skill-row"><span class="skill-label">{esc(key)}:</span> {esc(value)}</div>' for key, value in profile['skills'].items())
    result = swap_block(source, STYLE.pattern, f'<style>\n{css}</style>')
    result = swap_block(result, r'<!-- résumé-summary:start -->.*?<!-- résumé-summary:end -->', f"<p>{esc(profile['summary'])}</p>")
    result = swap_block(result, r'<!-- résumé-skills:start -->.*?<!-- résumé-skills:end -->', skills)
    old = 'Full-Stack Developer'
    if result.count(old) != 2:
        raise ValueError('Expected the general headline in the title and header')
    return result.replace(old, esc(profile['headline']))


def normalized(text):
    return ' '.join(text.casefold().replace('\u00ad', '').split())


def validate(pdf, document, profile):
    info = subprocess.check_output(['pdfinfo', str(pdf)], text=True)
    if not all(re.search(pattern, info, re.M) for pattern in (r'^Pages:\s+1$', r'^Page size: .*\(A4\)$', r'^Tagged:\s+yes$')):
        raise ValueError(f'{pdf.name}: expected one tagged A4 page')
    urls = subprocess.check_output(['pdfinfo', '-url', str(pdf)], text=True).splitlines()[1:]
    targets = sorted(line.split(maxsplit=2)[2] for line in urls if len(line.split()) >= 3 and line.split()[1] == 'Annotation')
    expected = sorted(html.unescape(url) for url in re.findall(r'<a\b[^>]*\bhref="([^"]+)"', document))
    if len(expected) != 8 or targets != expected:
        raise ValueError(f'{pdf.name}: expected eight matching links')
    markers = [*(['Skills'] if profile else []), 'Hebrew (native)', 'HackerU', 'Selected Projects', *PROJECTS]
    if profile:
        markers = [profile['summary'], 'Skills', *[f'{key}: {value}' for key, value in profile['skills'].items()], *markers[1:]]
    for flags in ([[], ['-raw']] if profile else [['-raw']]):
        text = subprocess.check_output(['pdftotext', *flags, str(pdf), '-'], text=True)
        text = normalized(text)
        cursor = 0
        for marker in markers:
            value = normalized(marker)
            position = text.find(value, cursor)
            if position < 0:
                raise ValueError(f'{pdf.name}: missing or out of order in {flags or "default"}: {marker}')
            cursor = position + len(value)


def main():
    chromium = os.environ.get('CHROMIUM') or next((p for name in ('chromium', 'chromium-browser', 'google-chrome') if (p := shutil.which(name))), None)
    if not chromium or any(not shutil.which(name) for name in ('pdfinfo', 'pdftotext')):
        raise SystemExit('Install Chromium and Poppler (pdfinfo, pdftotext) or set CHROMIUM.')
    source = BASE.read_text(encoding='utf-8')
    css = (HERE / 'application.css').read_text(encoding='utf-8')
    profiles = json.loads((HERE / 'profiles.json').read_text(encoding='utf-8'))
    filenames = [p['file'] for p in profiles]
    if len(set(filenames)) != len(filenames) or any(not re.fullmatch(r'CV_Adam_Zborovsky_[A-Za-z_]+\.pdf', f) for f in filenames):
        raise ValueError('Variant filenames must be unique and use the canonical prefix')
    docs = [(BASE.with_suffix('.pdf'), source, None), *((HERE / p['file'], variant(source, p, css), p) for p in profiles)]
    # A visible /home temporary directory works with the Chromium Snap sandbox.
    with TemporaryDirectory(prefix='resume-build-', dir=ROOT) as temp:
        folder = Path(temp)
        shutil.copytree(HERE / 'Fonts', folder / 'Resumes' / 'Fonts')
        for destination, document, profile in docs:
            pdf = folder / destination.name
            page = pdf.with_suffix('.html')
            page.write_text(document, encoding='utf-8')
            run = subprocess.run([
                chromium, '--headless', '--disable-gpu', f'--user-data-dir={folder / "chromium-profile"}',
                '--no-pdf-header-footer', f'--print-to-pdf={pdf}', page.as_uri(),
            ], capture_output=True, text=True, timeout=40)
            if run.returncode or not pdf.is_file():
                raise RuntimeError(f'Chromium failed to print {destination.name}: {run.stderr[-3000:]}')
            validate(pdf, document, profile)
        for destination, _, profile in docs:
            shutil.copyfile(folder / destination.name, destination)
            order = 'default and raw text' if profile else 'raw text (designed portfolio copy)'
            print(f'{destination.relative_to(ROOT)}: one tagged A4 page, eight matching links, {order} order verified')


if __name__ == '__main__':
    main()
