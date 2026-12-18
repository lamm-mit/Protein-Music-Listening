# A Formally Verified Encoding of Protein Sequence and Structure into Tonal Music

Markus J. Buehler

**[Open the listening guide](https://lamm-mit.github.io/Protein-Music-Listening/)** · [28 recordings and cues](https://lamm-mit.github.io/Protein-Music-Listening/#recordings) · [Download the long recordings](https://github.com/lamm-mit/Protein-Music-Listening/releases/tag/audio-v1)

## From a protein structure to a score

Start with [crambin in eight ensembles](https://lamm-mit.github.io/Protein-Music-Listening/#compare). Each two-note motif identifies a residue by its interval and rhythm. A second voice quotes another residue nearby in the folded chain. In S16, use the Melody and Contact buttons to follow the two lines separately. Compare the piano versions S14 and S16 at 0:11.4 to hear how moving one voice by an octave changes the texture.

[128 Proteins in Eight Ensembles](https://lamm-mit.github.io/Protein-Music-Listening/mixtape/) runs 3 hours, 15 minutes and 18 seconds. Search by Protein Data Bank identifier or filter by ensemble. Chapter times mark the start of the incoming piece during each eight-second crossfade.

## Between a sequence and a four-part score

[Compare the two settings of BWV 334](https://lamm-mit.github.io/Protein-Music-Listening/Chorales/#example). Listen to the soprano at 0:03. It plays D in the original and B♭ in the revoicing. The entrances and sounding pitch classes stay fixed. Reading all four parts distinguishes the two four-letter sequences, RIES and WGMC.

[Compare all 80 passages](https://lamm-mit.github.io/Protein-Music-Listening/Chorales/) at the same beat. The [21 MusicXML scores](https://lamm-mit.github.io/Protein-Music-Listening/Chorales/Scores.zip) include 16 medleys and five individual examples. Each medley encodes a 40-letter sequence.

[15 Proteins in Four Voices](https://lamm-mit.github.io/Protein-Music-Listening/proteins/) runs 3 hours, 54 minutes and 32 seconds. The 589 passages cover all 80 patterns. S28 plays 12 seconds from each score. Switch to the full mix to hear the passage in context. [Download the 15 scores and their sequences](https://lamm-mit.github.io/Protein-Music-Listening/proteins/Scores.zip).

To hear the same protein in both approaches, compare [S1](https://lamm-mit.github.io/Protein-Music-Listening/#S1) and [S24](https://lamm-mit.github.io/Protein-Music-Listening/#S24). The first follows crambin's 46 residues in order and includes its structural contacts. The second uses its sequence to select 12 four-part passages. Exact recovery in the four-part code uses the written notes. The recordings include instrumental decay and the long mixes include crossfades.

## Sound and credits

The structure-based examples use Alexander Holm's Salamander Grand Piano V3 under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). [Recording credits and adaptations](site/Piano-parts/ATTRIBUTION.md) · [Ensemble credits](site/mixtape/ATTRIBUTION.md)

The four-part recordings use the GeneralUser GS piano by S. Christian Collins. The long mixes are 48 kHz stereo MP3s. The 128-protein mix uses 192 kbit/s and the other three use 256 kbit/s.

## Run locally

Clone the repository and run the following commands at its root with Python 3.10 or later and GitHub CLI installed.

    gh release download audio-v1 --pattern '128-proteins.mp3' --dir site/mixtape
    gh release download audio-v1 --pattern 'PDB-15-four-part.mp3' --dir site/proteins
    gh release download audio-v1 --pattern 'Bach.mp3' --pattern 'Revoicings.mp3' --dir site/Chorales
    python3 tools/check.py
    python3 -m http.server 8000 --bind 127.0.0.1 --directory site

Open [the local guide](http://127.0.0.1:8000/) or open site/index.html directly to listen offline.

## Deployment

The [Publish listening site workflow](.github/workflows/pages.yml) runs manually. By default it fetches the four large files from the versioned release, checks all 51 files against SHA256SUMS, validates chapters and score archives, and publishes only the site directory to GitHub Pages. The relative audio paths work on the web and offline. Future audio changes should use a new release tag and an updated manifest so older editions remain reproducible.

For a lighter offline copy, run `python3 tools/preview.py` in a fresh clone. The preview folder includes all 28 samples, the score downloads and the short listening comparisons. The optional samples_only workflow input publishes this edition at the same address.
