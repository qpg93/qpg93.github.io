#!/usr/bin/env python3
"""Validate the de-identified draft preview with Python's standard library.

Build outside the public output directory first:
  hugo --buildDrafts --destination /tmp/qpg93-baby-preview --minify --panicOnWarning
  python3 scripts/check-pregnancy.py /tmp/qpg93-baby-preview
This checks structure and values, not clinical correctness or browser behavior.
"""
import math
from html.parser import HTMLParser
from pathlib import Path
import re
import sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('/tmp/qpg93-baby-preview')
page = (root / 'baby/index.html').read_text()
source = Path('content/posts/baby.md').read_text()


class Charts(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.references = []
        self.charts = []
        self.current = None
        self.diagrams = 0
        self.reading_notes = 0
        self.images = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = a.get('class', '').split()
        if a.get('id'):
            assert a['id'] not in self.ids, f'Duplicate id: {a["id"]}'
            self.ids.add(a['id'])
        self.references.extend(a.get('aria-labelledby', '').split())
        if tag == 'details' and 'reading-note' in classes:
            self.reading_notes += 1
        if tag == 'a' and a.get('href'):
            self.links.append(a['href'])
        if tag == 'img':
            self.images.append(a['src'])
            assert a.get('alt') and a.get('width') and a.get('height')
        if 'data-chart-key' in a:
            self.current = {'key': a['data-chart-key'], 'points': [], 'line': [], 'markers': 0,
                            'range': [], 'lengths': [], 'stems': [], 'tables': 0, 'values': [], 'labels': []}
            self.charts.append(self.current)
        if 'data-notes' in a:
            self.current = next(c for c in self.charts if c['key'] == a['data-notes'])
        if tag == 'figure' and 'pregnancy-diagram' in classes:
            self.diagrams += 1
        if self.current is not None:
            if 'mark' in classes:
                self.current['markers'] += 1
            if 'interval' in classes:
                self.current['range'].append(a['style'])
            if tag == 'rect' and 'opacity' not in a:
                self.current['lengths'].append(float(a['width']))
            if tag == 'line':
                self.current['stems'].append(tuple(float(a[k].rstrip('%')) for k in ('x1', 'y1')))
            if 'data-chart-point' in a:
                x, y = map(float, re.findall(r'--[xy]:([\d.]+)%', a['style']))
                assert 0 <= x <= 100 and 0 <= y <= 100
                assert a.get('aria-label') == f'{a["data-label"]}: {a["data-value"]}'
                self.current['points'].append((x, y))
                self.current['values'].append(a['data-value'])
                self.current['labels'].append(a['data-label'])
            if tag == 'table':
                self.current['tables'] += 1
            if tag == 'polyline':
                assert not self.current['line']
                self.current['line'] = [tuple(map(float, xy.split(','))) for xy in a['points'].split()]

    def handle_endtag(self, tag):
        if tag == 'figure':
            self.current = None


parsed = Charts()
parsed.feed(page)
references = ['/images/pregnancy/nuchal-translucency.webp', '/images/pregnancy/fetal-presentations.webp']
assert parsed.images == ['/images/pregnancy/nt-detail.svg'] + ['/images/pregnancy/servier-fetus.webp'] * 2
assert all(image in parsed.links for image in references)
assert 'https://smart.servier.com/smart_image/smart-fetus/' in parsed.links
assert 'https://creativecommons.org/licenses/by/4.0/' in parsed.links
assert 'https://creativecommons.org/licenses/by-nc-sa/4.0/' in parsed.links
for image in parsed.images + references:
    assert (root / image.lstrip('/')).is_file()
assert (root / 'images/pregnancy/ATTRIBUTION.txt').is_file()
assert not any('wikipedia.org' in link or 'wikimedia.org' in link for link in parsed.links)
assert not any('阅读说明' in text for text in [page, source])
assert 'CC BY-NC-SA 4.0' in page
assert len(parsed.charts) == 9
assert parsed.diagrams == 2
assert parsed.reading_notes == 7
assert 'record-matrix' in page and '800–850</strong>' in page
assert '参考界值' in page and '回望着猜一猜' in page
assert '术语速查' in page
expected = {
    'hcg': ['8988 mIU/mL', '20337 mIU/mL', '23226 mIU/mL', '39049 mIU/mL', '67225 mIU/mL'],
    'crl': ['2 mm', '5 mm', '8 mm', '32 mm', '65 mm'],
    'cervix': ['42 mm', '35 mm'],
    'bpd': ['38 mm', '50 mm', '55 mm', '62 mm'],
    'hc': ['130 mm', '177 mm', '200 mm', '234 mm'],
    'ac': ['116 mm', '161 mm', '173 mm', '213 mm'],
    'fl': ['22 mm', '34 mm', '38 mm', '47 mm'],
    'weight': ['About 385 g', 'About 486 g', '800–850 g (range; midpoint plotted)'],
    'ogtt': ['4.13 mmol/L', '6.74 mmol/L', '5.49 mmol/L'],
}
assert {c['key'] for c in parsed.charts} == set(expected)
for chart in parsed.charts:
    assert chart['values'] == expected[chart['key']], f'Data mismatch: {chart["key"]}'
    if chart['key'] in ('bpd', 'hc', 'ac', 'fl'):
        assert chart['labels'] == ['16w6d', '20w6d', '22w6d', '25w6d']
        assert [x for x, _ in chart['points']] == [0, 44.444, 66.667, 100]
    assert len(chart['points']) == len(chart['values']) >= 2 and chart['tables'] == 1
    if chart['key'] in ('crl', 'cervix'):
        scale = 80 if chart['key'] == 'crl' else 50
        assert chart['lengths'] == [100 * float(v.split()[0]) / scale for v in chart['values']]
        continue
    coordinates = chart['stems'] if chart['key'] == 'ogtt' else chart['line']
    assert len(coordinates) == len(chart['points'])
    assert all(math.dist(a, b) < .001 for a, b in zip(chart['points'], coordinates))
    if chart['key'] == 'weight':
        # Only the two single estimates get dots. Show the final range, not a third dot.
        assert chart['markers'] == 2 and chart['range'] == ['top:15%;bottom:80%']
    else:
        assert chart['markers'] == len(chart['points']) and not chart['range']
assert all(ref in parsed.ids for ref in parsed.references)
assert 'ZgotmplZ' not in page and '<!-- raw HTML omitted -->' not in page
assert 'date: 2026-05-16' in source
assert 'title: "共同成长的日子（持续更新）"' in source
assert re.search(r'^draft: (?:true|false)$', source, re.M)
assert 'subtitle:' not in source
assert 'Emma' in source and 'Yoyo' in source
assert not re.search(r'妈妈|妻子|\b\d{17}[\dXx]\b|(?<!\d)1[3-9]\d{9}(?!\d)|\d{1,3}\s*岁', source)
# Preserve the article date, but do not include calendar dates for visits.
assert not re.search(r'202[67][-年/]\d{1,2}[-月/]\d{1,2}', source.replace('date: 2026-05-16', ''))
for marker in ['800–850', '825', 'Chat estimates', '宫颈', '116.25', '3353', '4.13', '6.74', '5.49']:
    assert marker in page, marker
assert 'https://www.nhs.uk/pregnancy/your-pregnancy-care/12-week-scan/' in page
assert 'https://www.nhs.uk/pregnancy/labour-and-birth/if-your-baby-is-breech/' in page
assert (root / 'js/charts.js').is_file() and (root / 'css/charts.css').is_file()
print('OK: 9 chart series, aligned visits, estimates, tables, illustrations, licenses and privacy guards')
