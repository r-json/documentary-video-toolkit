# Verified Cinema Serif Fonts (`assets/fonts/`)

These static TrueType serif fonts are tracked in Git as the canonical subtitle typeface library for all `film_XX/` projects. **Silent fallback to Arial, DejaVu Sans, Roboto, Helvetica, or any sans-serif font is a critical build failure** enforced by `tools/validate_film_build.py`.

## Bundled Verified Fonts
- **`CormorantGaramond-Medium.ttf`** *(Default)* — `Cormorant Garamond Medium` (static weight, safe for `libass`/FFmpeg)
- **`CormorantGaramond-SemiBold.ttf`** — `Cormorant Garamond SemiBold` (static weight)
- **`EBGaramond-Medium.ttf`** — `EB Garamond Medium` (static weight)
- **`LibreBaskerville-Regular.ttf`** — `Libre Baskerville Regular` (static weight)

## Verification & Re-Download
Run from the repository root:
```bash
python3 tools/ensure_cinema_fonts.py --verify
```
To re-download any missing font into `assets/fonts/` (and optionally copy into `film_XX/project/fonts/`):
```bash
python3 tools/ensure_cinema_fonts.py --copy-to film_01/project/fonts
```

## Scene Typography (`assets/fonts/editorial/`)
Used inside motion graphics only, never for subtitles. Added for the layered engine: `BarlowCondensed-Bold.ttf` (headlines), `ReenieBeanie.ttf` (handwriting), `CaveatBrush-Regular.ttf` (marker). All fonts here are SIL Open Font License; licence texts are in `assets/fonts/licenses/`.
