import argparse
import json
import re
from pathlib import Path

from openpyxl import load_workbook
from PIL import Image, ImageDraw, ImageFont, ImageOps

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}


def clean(v):
    return "" if v is None else str(v).strip()


def parse_tags(value):
    parts = re.split(r"[,，;；/、\n]+", clean(value))
    return [re.sub(r"\s*\d+\s*$", "", p).strip() for p in parts if re.sub(r"\s*\d+\s*$", "", p).strip()]


def images_in(path):
    if not path or not path.exists():
        return []
    if path.is_file():
        return [path] if path.suffix.lower() in IMAGE_EXTS else []
    return sorted(p for p in path.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS)


def resolve_hyperlink(cell, excel_path):
    target = cell.hyperlink.target if cell.hyperlink and cell.hyperlink.target else ""
    if not target or re.match(r"^[a-z]+://", target, re.I):
        return []
    p = Path(target.replace("/", "\\"))
    if not p.is_absolute():
        p = (excel_path.parent / p).resolve()
    return images_in(p)


def thumb(path, size=(220, 280)):
    try:
        im = Image.open(path).convert("RGB")
        return ImageOps.contain(im, size, Image.Resampling.LANCZOS)
    except Exception:
        return None


def contact_sheet(records, output):
    font = ImageFont.load_default()
    for batch_no in range(0, len(records), 6):
        rows = records[batch_no:batch_no + 6]
        canvas = Image.new("RGB", (1800, 360 * len(rows)), "white")
        draw = ImageDraw.Draw(canvas)
        for rix, rec in enumerate(rows):
            y = rix * 360
            draw.text((10, y + 10), rec["sku"], fill="black", font=font)
            draw.text((10, y + 30), "FLAT", fill="black", font=font)
            x = 130
            for p in rec["flat_references"][:3]:
                im = thumb(Path(p))
                if im:
                    canvas.paste(im, (x, y + 45)); x += 235
            draw.text((820, y + 30), "ON_BODY", fill="black", font=font)
            x = 820
            for p in rec["on_body_images"][:4]:
                im = thumb(Path(p), (220, 280))
                if im:
                    canvas.paste(im, (x, y + 45)); x += 235
            draw.line((0, y + 359, 1800, y + 359), fill="#999999")
        canvas.save(output / f"contact_{batch_no // 6 + 1:02d}.jpg", quality=90)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--excel", required=True)
    ap.add_argument("--root", required=True)
    ap.add_argument("--sheet", default="AIGC需求")
    ap.add_argument("--output", required=True)
    args = ap.parse_args()
    excel, root, output = Path(args.excel), Path(args.root), Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    wb = load_workbook(excel, data_only=False)
    ws = wb[args.sheet]
    headers = {clean(c.value): c.column for c in ws[1] if clean(c.value)}
    required = ["SKU", "场景需求", "模特性别", "平铺图"]
    missing = [x for x in required if x not in headers]
    if missing:
        raise SystemExit(f"Missing columns: {missing}")
    rows = {}
    for row in range(2, ws.max_row + 1):
        sku = clean(ws.cell(row, headers["SKU"]).value)
        if sku:
            rows.setdefault(sku, []).append(row)
    records = []
    for folder in sorted(p for p in root.iterdir() if p.is_dir()):
        sku = folder.name
        variants = []
        for row in rows.get(sku, []):
            flat_cell = ws.cell(row, headers["平铺图"])
            flats = resolve_hyperlink(flat_cell, excel)
            if not flats:
                display = clean(flat_cell.value)
                candidate = (excel.parent / display).resolve() if display else None
                flats = images_in(candidate) if candidate else []
            variants.append({
                "excel_row": row,
                "scene_tags": parse_tags(ws.cell(row, headers["场景需求"]).value),
                "gender": clean(ws.cell(row, headers["模特性别"]).value),
                "flat_display": clean(flat_cell.value),
                "flat_references": [str(p) for p in flats],
                "fit": clean(ws.cell(row, headers.get("版型", 0)).value) if headers.get("版型") else "",
                "notes": clean(ws.cell(row, headers.get("需求备注", 0)).value) if headers.get("需求备注") else "",
            })
        chosen = variants[0] if len(variants) == 1 else {}
        records.append({
            "sku": sku, "folder": str(folder), "row_variants": variants,
            "needs_duplicate_row_review": len(variants) != 1,
            "scene_tags": chosen.get("scene_tags", []), "gender": chosen.get("gender", ""),
            "flat_references": chosen.get("flat_references", []),
            "on_body_images": [str(p) for p in images_in(folder / "上身")],
            "root_images": [str(p) for p in images_in(folder)],
            "aigc_images": [str(p) for p in images_in(folder / "AIGC")],
        })
    (output / "batch_manifest.json").write_text(json.dumps({"excel": str(excel), "root": str(root), "records": records}, ensure_ascii=False, indent=2), encoding="utf-8")
    contact_sheet(records, output)
    print(json.dumps({"sku_folders": len(records), "matched": sum(bool(r["row_variants"]) for r in records), "duplicate_or_missing": sum(r["needs_duplicate_row_review"] for r in records), "output": str(output)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
