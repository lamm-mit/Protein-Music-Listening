"""Build the listening guide from a clone without fetching the four long recordings."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
from hashlib import sha256
import re
import shutil

root = Path(__file__).resolve().parents[1]
src = root / 'site'
out = root / 'preview'
long_files = {'mixtape/128-proteins.mp3', 'proteins/PDB-15-four-part.mp3',
              'Chorales/Bach.mp3', 'Chorales/Revoicings.mp3'}
expected = {}
for row in (root / 'SHA256SUMS').read_text().splitlines():
    digest, path = row.split('  ', 1)
    name = Path(path).relative_to('site').as_posix()
    assert '..' not in Path(name).parts
    if name not in long_files:
        expected[name] = digest
assert len(expected) == 47
out.mkdir(exist_ok=True)
for name, digest in expected.items():
    f = src / name
    assert not f.is_symlink() and f.resolve().is_relative_to(src)
    assert sha256(f.read_bytes()).hexdigest() == digest, name
    target = out / name
    target.parent.mkdir(exist_ok=True, parents=True)
    shutil.copyfile(f, target)

home = out / 'index.html'
s = home.read_text()
s = s.replace('Mixtape of 128 proteins', 'Eight ensembles · 2:08')
s = s.replace('Mixtapes of 80 chorale passages', 'Bach and revoicings · 10 passages')
s = s.replace('15 proteins in four voices · 3:54:32', '15 proteins in four voices · 3:00')
s = s.replace('Play the two mixtapes', 'Compare ten passages')
s = s.replace('Hear 12 seconds of each chain in S28 or play all 15 complete scores. The medley covers all 80 patterns.',
              'Play a 12-second excerpt from each of 15 chains. Choose a chapter to hear an individual example.')
s = s.replace('Open the chapter player · 3:54:32', 'Open the chapter player · 3:00')
home.write_text(s)

# Use the actual eight-ensemble preview, with the original credit and score index.
mix = out / 'mixtape/index.html'
s = mix.read_text()
s = s[:s.index('<h1>')] + '''<h1>Eight ensembles</h1>
<p>Markus J. Buehler</p>
<p>Listen for changes of instrumentation as the music moves through eight ensembles in this two-minute selection from the 128-protein collection.</p>
<audio controls preload="metadata" style="width:100%" src="Eight-ensembles-preview.mp3"></audio>
<nav><a href="Eight-ensembles-preview.mp3" download>Download the preview</a>
<a href="tracklist.csv">All 128 scores and chapter times</a>
<a href="../index.html#S10">Hear the opening of the ambient mix</a></nav>
</header><footer><a href="ATTRIBUTION.md">Recording credits</a></footer></body></html>'''
mix.write_text(s)

# Both shorter comparisons have complete, synchronized audio in S21/S22 and S26/S27.
pairs = out / 'Chorales/index.html'
s = pairs.read_text().replace('src="Bach.mp3"', 'src="../S26_audio.mp3"')
s = s.replace('<option value="all">80 passages · Full mixtapes</option>',
              '<option value="first" selected>Medley 1 · S26 and S27</option>')
s = s.replace('<option value="first">Medley 1 · S26 and S27</option>', '')
s = s.replace(" all:['Bach.mp3','Revoicings.mp3',80],", '')
s = re.sub('<a href="Bach.mp3".*?href="Scores.zip"', '<a href="Scores.zip"', s)
s = re.sub('<p>The two mixtapes.*?</p>', '<p>The first medley contains ten passages. Choose BWV 334 from the comparison menu to hear the individual pair from Fig 13a.</p>', s)
pairs.write_text(s)

# S28 has exactly 15 excerpts of 12 seconds each.
album = out / 'proteins/index.html'
s = album.read_text().replace('Each chapter plays the full sequence of one protein chain.',
                               'Each chapter plays 12 seconds of a different protein chain.')
s = s.replace('src="PDB-15-four-part.mp3"', 'src="../S28_audio.mp3"')
s = s.replace('let short=false,', 'let short=true,').replace('time.textContent=c.start;', 'time.textContent=mmss(i*12);')
s = re.sub('<div class="modes">.*?</div>', '<strong>15 excerpts · 3:00</strong>', s)
s = re.sub('<a href="PDB-15-four-part.mp3".*?</a>', '', s)
s = s.replace(' Switching to the full mix takes you to the matching moment. The full recording uses eight-second crossfades.', '')
s = re.sub(r'function mode\(change\).*?\ndata.forEach', 'data.forEach', s, flags=re.S)
s = re.sub(r"el\('whole'\).onclick=.*?\n", '', s)
album.write_text(s)

class Links(HTMLParser):
    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ('href', 'src') and not value.startswith('https://'):
                path = (page.parent / urlsplit(value).path).resolve()
                assert path.relative_to(out).as_posix() in expected, value

assert {p.relative_to(out).as_posix() for p in out.rglob('*') if p.is_file()} == set(expected)
for page in out.rglob('*.html'):
    Links().feed(page.read_text())
assert len(re.findall('<article id="S', home.read_text())) == 28
print('Verified all 28 samples, scores, previews and relative links.')
