"""Offline audit of the Paper XXX R06-A1 PDF, citation map and code listings.

Use python -B tools/audit_pdf.py [--doi 10.5281/zenodo.NUMBER] from the
extracted edition. PyMuPDF 1.26.6. No file writes or network requests.
The DOI is checked against the PDF, URLs and optional supplied identifier.
This does not establish registration, resolution, release or author consent.
"""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import argparse
import csv
import json
import re
import fitz

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--doi', help='expected Zenodo version DOI, bare or https://doi.org/ URL')
parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1],
                    help='extracted package directory')
args = parser.parse_args()
R = args.root.resolve()
pdf = R / 'Paper_XXX_R06_A1_Final.pdf'
doc = fitz.open(pdf)
ZEN = re.compile(r'10\.5281/zenodo\.\d+', flags=re.I)
OLD = re.compile(r'author\s+review|not\s+for\s+distribution', flags=re.I)


def check(ok, message):
    if not ok:
        raise SystemExit('FAIL ' + message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def normalize(text):
    return ''.join(text.split())


def visual(page):
    return ' '.join(page.get_text().replace('-\n', '').split())


def code(i):
    blocks = doc[i - 1].get_text('dict')['blocks']
    return ''.join(s['text'] for b in blocks for line in b.get('lines', []) for s in line['spans']
                   if s['font'] == 'DejaVuSansMono' and s['size'] < 8.65)


def footer_start(page):
    return page.rect.height - 64


def body(page):
    return page.get_text(clip=fitz.Rect(0, 0, page.rect.width, footer_start(page)))


def foot(page):
    return page.get_text(clip=fitz.Rect(0, footer_start(page), page.rect.width, page.rect.height))


check(len(doc) >= 58 and len(doc.get_toc()) >= 23 and doc.get_toc()[-1][2] == 58, 'pagination')
check(doc.metadata['subject'].startswith('Paper XXX R06') and doc.embfile_count() == 0, 'metadata')
check(not OLD.search(str(doc.metadata)), 'review wording in PDF metadata')
title = normalize(body(doc[0]))
dois = set(ZEN.findall(title))
check(len(dois) == 1, 'expected a distinct Zenodo DOI in the title block above the footer')
doi = next(iter(dois))
if args.doi:
    check(doi == args.doi.removeprefix('https://doi.org/').strip(), 'version DOI differs from --doi')
check(doi != '10.5281/zenodo.25694182', 'version DOI reuses prior Paper XXX R03')
url = 'https://doi.org/' + doi
for contact in ['info@eitnetworks.org', 'mmladenski077@gmail.com', '0009-0009-8343-662X']:
    check(contact in title, 'title contact ' + contact)
for fragment in ['Rights', 'CC BY-NC-ND 4.0', 'PolyForm Noncommercial', '1.0.0']:
    check(normalize(fragment).lower() in title.lower(), 'title licence text ' + fragment)
check(any(x.get('uri') == url and x['from'].y1 < footer_start(doc[0]) for x in doc[0].get_links()),
      'title DOI link above the footer')

urls = set()
targets = defaultdict(list)
figures = []
inside = 0
for i, p in enumerate(doc, 1):
    text = visual(p)
    check(len(text) > (770 if i < 58 else 70) and '??' not in text and '\ufffd' not in text, 'text ' + str(i))
    check('XXX/R06' in normalize(text) and not OLD.search(text), 'header or watermark ' + str(i))
    footer = ' '.join(foot(p).split())
    check(footer.endswith(' ' + str(i)) and 'PREPRINT' in footer.upper()
          and ZEN.findall(footer) == [doi], 'footer text ' + str(i))
    check(any(link.get('uri') == url and link['from'].y0 >= footer_start(p) for link in p.get_links()),
          'footer DOI link ' + str(i))
    for b in p.get_text('blocks'):
        check(b[0] >= 1 and b[2] < p.rect.width and b[1] >= 1 and b[3] < p.rect.height, 'bounds ' + str(i))
    if 'Figure ' in text:
        figures.append(i)
    for link in p.get_links():
        if link['kind'] == 4:
            inside += 1
            check(0 <= link.get('page', -1) < len(doc), 'internal link ' + str(i))
        key = link.get('nameddest', '')
        if key.startswith('cite.'):
            check(58 <= link['page'] + 1 <= len(doc), key)
            targets[key[5:]].append((i, link['page'] + 1))
        if i >= 58 and link.get('uri') and link['from'].y1 < footer_start(p):
            urls.add(link['uri'])
check(len(figures) == 6, 'figure count')

with (R / 'Paper_XXX_R06_A1_References.csv').open(encoding='utf-8-sig', newline='') as f:
    entries = list(csv.DictReader(f))
check(len(targets) == len(entries) == len({x['Source URL'] for x in entries}) >= 101, 'bibliography')
check(set(targets) == {x['Key'] for x in entries}, 'citation keys')
zenodo = {}
for i, row in enumerate(entries, 1):
    key = row['Key']
    citations = targets[key]
    src = row['Source URL']
    check(row['No.'] == str(i) and src in urls and (not row['Additional source'] or row['Additional source'] in urls), key)
    check(len({r for _, r in citations}) == 1 and row['Reference page'] == str(citations[0][1]), key)
    check(row['Citation links'] == str(len(citations)) and row['First cited on page'] == str(citations[0][0]), key)
    check(row['All citing pages'] == ', '.join(map(str, sorted({x for x, _ in citations}))), key)
    if 'zenodo' in src.lower() or 'zenodo' in row.get('Full LaTeX entry', '').lower():
        ref = src.removeprefix('https://doi.org/')
        check(ZEN.fullmatch(ref) and ref != doi, 'bibliography DOI ' + key)
        p = doc[citations[0][1] - 1]
        section = re.search(r'(?ms)^\s*\[' + str(i) + r'\](.*?)(?=^\s*\[\d+\]|\Z)', body(p))
        check(section and ZEN.findall(normalize(section.group(1))) == [ref], 'visible reference DOI ' + key)
        check(any(x.get('uri') == src and x['from'].y1 < footer_start(p) for x in p.get_links()),
              'reference DOI link ' + key)
        zenodo[key] = ref
check({'prior', 'p23', 'p24', 'p25', 'p26', 'p27', 'p28', 'p29'} <= set(zenodo), 'eight existing Zenodo records')

signed = normalize(body(doc[34]) + body(doc[35])).replace('−', '-')
check('-T3,-T2,T1' in signed and re.search(r'determinant(?:is|=)?-1\b', signed), 'signed permutation pp.35–36')
words = doc[37].get_text('words')
triples = [(a,b,c) for a,b,c in zip(words, words[1:], words[2:]) if [a[4], b[4], c[4]] == ['vary', 't', 'at']]
check(triples, 'separate words "vary t at" p.38')
gap = triples[0][2][0] - triples[0][1][2]
check(gap > 0 or triples[0][1][5:7] != triples[0][2][5:7], 'spacing after t p.38')
check('exceptional-setcalculation' in normalize(visual(doc[48])), 'calculation p.49')
s = ''.join(code(i) for i in range(54,58))
files = [R / 'extra' / n for n in ('Witness.lean', 'Threshold.lean')]
check(normalize(s) == normalize(''.join(f.read_text(encoding='utf-8') for f in files)), 'all visible Lean characters')
for f in files + [R / 'r05_evidence/remote/official.log']:
    check(digest(f) in visual(doc[51]), f.name + ' printed digest')
check('19,998' in visual(doc[13]) and '302-line' in visual(doc[44]), 'R04 boundary')
for i,fragment in [(1,'Lean 4.20.0'),(2,'separate clean directories'),(46,'29-line transcripts'),
    (49,'rejected the altered lower bound on both hosts'),(51,'Both hosts checked the four exact polynomial bounds'),
    (52,'77cfc4d1a4f6'),(53,'expected diagnostic'),(57,'theorem first42')]:
    check(normalize(fragment) in normalize(visual(doc[i-1])), str(i) + ' ' + fragment)
print(json.dumps({'revision':'R06-A1', 'file':pdf.name, 'sha256':digest(pdf), 'pages':len(doc),
    'status':'PREPRINT', 'figures':figures, 'bookmarks':len(doc.get_toc()),
    'version_doi':doi, 'linked_preprint_footers':len(doc), 'visible_zenodo_references':zenodo,
    'title_contacts_and_rights':'checked', 'review_watermarks':0, 'signed_permutation_determinant':-1,
    't_at_word_gap_pt':round(gap,3), 'calculation_spelling':'checked',
    'distinct_references':len(targets), 'bibliography_pages':list(range(58,len(doc)+1)),
    'citation_links':sum(map(len,targets.values())), 'internal_links':inside, 'unresolved_internal_targets':0,
    'bibliography_urls_in_pdf':len(urls), 'live_url_retest':False,
    'complete_listings_pages':[54,55,56,57], 'nonwhitespace_characters_matched':len(normalize(s)),
    'source_sha256':{p.name:digest(p) for p in files}, 'formal_comparison':[52,53]}, indent=2))
