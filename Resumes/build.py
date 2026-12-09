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
PROFILE = re.compile(r'<!-- résumé-profile:start -->.*?<!-- résumé-profile:end -->', re.S)
PROJECTS = ('VAM Store', 'Layover', 'Orpheus')


def variant(source, profile):
    esc = html.escape
    skills = ''.join(f'<p><strong>{esc(key)}:</strong> {esc(value)}</p>' for key, value in profile['skills'].items())
    section = f"<p>{esc(profile['summary'])}</p>\n<section><h2>Skills</h2>{skills}</section>"
    result, count = PROFILE.subn(lambda _: section, source)
    if count != 1:
        raise ValueError('Expected exactly one résumé profile in the base HTML')
    old = 'Full-Stack Developer'
    if result.count(old) != 2:
        raise ValueError('Expected the general headline in the title and header')
    return result.replace(old, esc(profile['headline']))


def validate(pdf):
    info = subprocess.check_output(['pdfinfo', str(pdf)], text=True)
    if not all(re.search(pattern, info, re.M) for pattern in (r'^Pages:\s+1$', r'^Page size: .*\(A4\)$', r'^Tagged:\s+yes$')):
        raise ValueError(f'{pdf.name}: expected one tagged A4 page')
    urls = subprocess.check_output(['pdfinfo', '-url', str(pdf)], text=True).splitlines()[1:]
    if sum(line.split()[1] == 'Annotation' for line in urls if len(line.split()) >= 3) != 8:
        raise ValueError(f'{pdf.name}: expected eight links')
    for flags in ([], ['-raw']):
        text = subprocess.check_output(['pdftotext', *flags, str(pdf), '-'], text=True)
        projects = text[text.index('Selected Projects'):]
        order = [projects.index(name) for name in (*PROJECTS, 'Education', 'Languages')]
        if order != sorted(order) or 'Russian (fluent)' not in projects:
            raise ValueError(f'{pdf.name}: unreadable or altered reading order')


def main():
    chromium = os.environ.get('CHROMIUM') or next((p for name in ('chromium', 'chromium-browser', 'google-chrome') if (p := shutil.which(name))), None)
    if not chromium or any(not shutil.which(name) for name in ('pdfinfo', 'pdftotext')):
        raise SystemExit('Install Chromium and Poppler (pdfinfo, pdftotext) or set CHROMIUM.')
    source = BASE.read_text(encoding='utf-8')
    profiles = json.loads((HERE / 'profiles.json').read_text(encoding='utf-8'))
    filenames = [p['file'] for p in profiles]
    if len(set(filenames)) != len(filenames) or any(not re.fullmatch(r'CV_Adam_Zborovsky_[A-Za-z_]+\.pdf', f) for f in filenames):
        raise ValueError('Variant filenames must be unique and use the canonical prefix')
    docs = [(BASE.with_suffix('.pdf'), source), *((HERE / p['file'], variant(source, p)) for p in profiles)]
    # A visible /home temporary directory works with the Chromium Snap sandbox.
    with TemporaryDirectory(prefix='resume-build-', dir=ROOT) as temp:
        folder = Path(temp)
        for destination, document in docs:
            pdf = folder / destination.name
            page = pdf.with_suffix('.html')
            page.write_text(document, encoding='utf-8')
            run = subprocess.run([
                chromium, '--headless', '--disable-gpu', f'--user-data-dir={folder / "chromium-profile"}',
                '--no-pdf-header-footer', f'--print-to-pdf={pdf}', page.as_uri(),
            ], capture_output=True, text=True, timeout=40)
            if run.returncode or not pdf.is_file():
                raise RuntimeError(f'Chromium failed to print {destination.name}: {run.stderr[-3000:]}')
            validate(pdf)
        for destination, _ in docs:
            shutil.copyfile(folder / destination.name, destination)
            print(f'{destination.relative_to(ROOT)}: one tagged A4 page, eight links, reading order verified')


if __name__ == '__main__':
    main()
