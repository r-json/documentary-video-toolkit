"""Restrained film-print grade for Rec.709 footage: LUT at 78%, gentle balance, soft shoulder, light grain, slight bloom.

The original look uses Presetpro's "Gold 200" LUT. Its terms do not allow passing the file on, so it is not in this
repository. Download it free from Presetpro and save it beside this file as gold_200.cube:
  https://www.presetpro.com/best-free-luts-lookup-tables-in-2024/   (section "Gold 200 LUT")
Every grade then uses it, with its original settings. Without it you get warm_negative_film.cube, a substitute made by
make_luts.py, with settings balanced for that file."""

from pathlib import Path

ORIGINAL_LUT = "gold_200.cube"
SUBSTITUTE_LUT = "warm_negative_film.cube"
ORIGINAL = dict(gs="0.008", gm="0.005", gh="0.015", contrast="1.14",
                curve="0/0.025 0.18/0.15 0.50/0.50 0.68/0.60 0.78/0.64 0.86/0.67 0.94/0.70 1/0.72")
SUBSTITUTE = dict(gs="0.000", gm="0.000", gh="0.005", contrast="1.06", curve="0/0.015 0.18/0.155 0.50/0.50 0.78/0.765 1/0.95")


def resolve_lut(lut_path: Path) -> Path:
    """Prefer the original LUT when it is installed next to the substitute."""
    lut_path = Path(lut_path)
    original = lut_path.with_name(ORIGINAL_LUT)
    return original if lut_path.name == SUBSTITUTE_LUT and original.is_file() else lut_path


def build_film_print_grade(input_label: str, output_label: str, lut_path: Path) -> str:
    lut_path = resolve_lut(lut_path)
    s = SUBSTITUTE if lut_path.name == SUBSTITUTE_LUT else ORIGINAL
    lut_esc = str(lut_path).replace(":", "\\:")
    return (
        f"[{input_label}]format=gbrp,split=2[grade_neutral][grade_lut_in];"
        f"[grade_lut_in]lut3d=file='{lut_esc}':interp=tetrahedral[grade_gold];"
        f"[grade_neutral][grade_gold]blend=all_mode=normal:all_opacity=0.78[grade_print];"
        f"[grade_print]colorbalance=rs=-0.020:gs={s['gs']}:bs=0.025:"
        f"rm=0.005:gm={s['gm']}:bm=-0.010:"
        f"rh=0.030:gh={s['gh']}:bh=-0.025,"
        f"eq=contrast={s['contrast']}:saturation=1.04,"
        f"curves=master='{s['curve']}',"
        f"noise=c0s=2:c0f=t+u:c1s=1:c1f=t+u,"
        f"split=2[grade_clean][grade_soft];"
        f"[grade_soft]gblur=sigma=1.4:steps=2[grade_blur];"
        f"[grade_clean][grade_blur]blend=all_mode=normal:all_opacity=0.12,"
        f"format=yuv420p[{output_label}]"
    )
