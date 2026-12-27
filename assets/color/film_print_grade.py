"""Restrained film-print grade for Rec.709 footage: LUT at 78%, gentle balance, soft shoulder, light grain, slight bloom."""

from pathlib import Path


def build_film_print_grade(input_label: str, output_label: str, lut_path: Path) -> str:
    lut_esc = str(lut_path).replace(":", "\\:")
    return (
        f"[{input_label}]format=gbrp,split=2[grade_neutral][grade_lut_in];"
        f"[grade_lut_in]lut3d=file='{lut_esc}':interp=tetrahedral[grade_gold];"
        f"[grade_neutral][grade_gold]blend=all_mode=normal:all_opacity=0.78[grade_print];"
        f"[grade_print]colorbalance=rs=-0.020:gs=0.000:bs=0.025:"
        f"rm=0.005:gm=0.000:bm=-0.010:"
        f"rh=0.030:gh=0.005:bh=-0.025,"
        f"eq=contrast=1.06:saturation=1.04,"
        f"curves=master='0/0.015 0.18/0.155 0.50/0.50 0.78/0.765 1/0.95',"
        f"noise=c0s=2:c0f=t+u:c1s=1:c1f=t+u,"
        f"split=2[grade_clean][grade_soft];"
        f"[grade_soft]gblur=sigma=1.4:steps=2[grade_blur];"
        f"[grade_clean][grade_blur]blend=all_mode=normal:all_opacity=0.12,"
        f"format=yuv420p[{output_label}]"
    )
