"""Check the exact public file set, file integrity and relative paths before publishing."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import hashlib, csv, re, json, zipfile

base=Path(__file__).resolve().parents[1]
site=base/'site'
expected={}
for line in (base/'SHA256SUMS').read_text().splitlines():
    signature, key=line.split('  ',1)
    expected[base/key]=signature
actual={p for p in site.rglob('*') if p.is_file() and p.name != '.DS_Store'}
if actual!=set(expected):
    raise SystemExit(f'File mismatch. Missing {set(expected)-actual}. Extra {actual-set(expected)}.')
assert len(actual)==51
for f in actual:
    assert not f.is_symlink() and f.resolve().is_relative_to(site)
    assert f.suffix.lower() in {'','.html','.mp3','.flac','.zip','.md','.json','.csv'}
    h=hashlib.sha256()
    with f.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024*1024),b''):
            h.update(chunk)
    assert h.hexdigest()==expected[f], f
    if f.suffix in {'.csv','.html','.md','.json'}:
        text=f.read_text()
        assert not any(term in text for term in ('/Users/', 'file://','/private/tmp/', 'Protein Signature Music')), f
class Links(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.parent=path.parent
        self.feed(path.read_text())
    def handle_starttag(self,tag,attributes):
        for key,value in attributes:
            if key not in ('href','src'): continue
            url=urlsplit(value)
            if url.scheme=='https':continue
            assert not url.scheme and not url.netloc and not url.path.startswith('/'),value
            assert (self.parent/unquote(url.path)).resolve() in actual,value
for path in [site/'index.html',site/'mixtape/index.html',site/'Chorales/index.html',site/'proteins/index.html']: Links(path)
with (site/'audio_index.csv').open(encoding='utf-8-sig') as source:
    rows=list(csv.DictReader(source))
assert [r['label'] for r in rows]==[f'S{i} Audio' for i in range(1,29)]
for r in rows:
    assert expected[site/r['filename']]==r['sha256']
for part in ['Melody','Contact','Harmony','Bass']:
    assert site/'Piano-parts'/f'{part}.flac' in actual
with (site/'mixtape/tracklist.csv').open(encoding='utf-8-sig') as source:
    songs=list(csv.DictReader(source))
player=(site/'mixtape/index.html').read_text()
data=json.loads(re.search(r'const data=(\[.*?\]),end=',player).group(1))
assert len(data)==len(songs)==128
assert len(set(d['palette'] for d in data))==8
for i,(row,track) in enumerate(zip(data,songs),1):
    assert all(row[k]==track[k] for k in ['number','pdb','palette','start_seconds','tempo','title'])
    assert int(row['number'])==i
    if i>1: assert float(row['start_seconds'])>float(data[i-2]['start_seconds'])
chorales=site/'Chorales'
with (chorales/'tracklist.csv').open(encoding='utf-8-sig') as source:
    passages=list(csv.DictReader(source))
expected_chapters=json.loads(re.search(r'const chapters=(\[.*?\]);',(chorales/'index.html').read_text()).group(1))
assert len(passages)==len(expected_chapters)==80
for i,(c,t) in enumerate(zip(passages,expected_chapters)):
    assert all(c[k]==str(t[k]) for k in c)
    assert int(c['start_seconds'])==24*i and int(c['medley'])==1+i//10
    assert int(c['original_rank'])%80==int(c['revoicing_rank'])%80==i
    assert c['original_rank']!=c['revoicing_rank']
with zipfile.ZipFile(chorales/'Scores.zip') as archive:
    manifest=json.loads(archive.read("scores.json"))
    assert len(manifest["scores"])==21
    assert set(archive.namelist())=={x+'.musicxml' for x in manifest['scores']}|{'scores.json'}
    for key,info in manifest["scores"].items():
        assert hashlib.sha256(archive.read(key+'.musicxml')).hexdigest()==info['musicxml_sha256']
album=site/'proteins'
with (album/'tracklist.csv').open(encoding='utf-8-sig') as source:
    chains=list(csv.DictReader(source))
assert len(chains)==len(set(r['chain'] for r in chains))==15
assert sum(int(r['n']) for r in chains)==2336
with zipfile.ZipFile(album/'Scores.zip') as archive:
    assert len(archive.namelist())==16
    for i,r in enumerate(chains):
        assert hashlib.sha256(archive.read(r['filename'])).hexdigest()==r["sha256"]
        if i:
            assert float(r['start_seconds'])==float(chains[i-1]['start_seconds'])+float(chains[i-1]['seconds'])-6
assert float(chains[-1]['start_seconds'])+float(chains[-1]['seconds'])+2==14072
nbytes=sum(p.stat().st_size for p in actual)
assert nbytes<1_000_000_000
print(f'Validated {len(actual)} files, {len(songs)} structure-based chapters, {len(chains)} sequence-based chapters, {len(passages)} chorale chapters, {len(rows)} samples and all internal links ({nbytes:,} bytes).')
