# Portfolio documents and verification

The CV PDFs draw identity, publication, teaching, award, and employment facts from the same TypeScript records as the website. `public/resume.pdf` is updated as an alias of the industry résumé so old links remain accurate; the site links to the two clearly named documents.

## Regenerate the documents

Requires Node dependencies (`npm ci`), Python 3, DejaVu Sans fonts, and ReportLab 5.1.0.

```sh
python3 -m venv .venv-cv
.venv-cv/bin/pip install -r scripts/requirements-cv.txt
.venv-cv/bin/python scripts/generate-cvs.py
```

Outputs are written to `output/pdf/` and copied to `public/`. The generator runs `export-profile.mjs` to load shared data. Narrative résumé summaries are maintained in the generator; update them when the underlying research changes. The document update date is explicit in the footer and must be revised when issuing a new version.

Render every generated page before publishing:

```sh
mkdir -p /tmp/portfolio-cv-check
pdftoppm -scale-to 1400 -png output/pdf/academic-cv.pdf /tmp/portfolio-cv-check/academic
pdftoppm -scale-to 1400 -png output/pdf/industry-research-resume.pdf /tmp/portfolio-cv-check/industry
```

These PDFs contain selectable text and clickable links, but are not tagged PDFs and have not been certified for PDF accessibility. The website provides HTML versions of the core education, research, and teaching content.

## Build and check

```sh
npm run build
python3 scripts/check-site.py
```

The checker validates generated internal links and fragments, duplicate IDs, research status rendering, document presence, and metadata. It does not reproduce research experiments or substitute for visual and keyboard review.

## Social preview

The new SVG source is `public/research-social.svg`; run `node scripts/generate-social.mjs` after editing it to regenerate the raster image used by Open Graph metadata. Keep the graduation date consistent with `PROFILE.EXPECTED_GRADUATION`. Existing favicon/logo assets are retained.

## Record narration for Shorts

Shorts are narrated with [Kokoro](https://github.com/hexgrad/kokoro), a local text-to-speech model (Apache 2.0). It writes `public/shorts/<slug>/audio/card-NN.mp3` and a `manifest.json` with each word's timing, used for the caption highlight. A card with no recording, or whose text has changed since it was recorded, falls back to the browser voice.

One-time setup (needs Homebrew `ffmpeg` and `espeak-ng`, and [uv](https://docs.astral.sh/uv/)):

```sh
brew install ffmpeg espeak-ng
uv venv --python 3.12 .venv-tts
uv pip install --python .venv-tts/bin/python -r scripts/requirements-tts.txt pip
.venv-tts/bin/python -m spacy download en_core_web_sm
```

Record after adding or editing a short (unchanged cards are skipped):

```sh
npm run narrate -- oauth          # one short
npm run narrate -- --all          # every short
npm run narrate -- oauth --voice am_michael --force
```

Pronunciation fixes live in `src/components/shorts/pronunciations.json` and apply to both the recorded and the browser voice. Re-record with `--force` after changing them.
