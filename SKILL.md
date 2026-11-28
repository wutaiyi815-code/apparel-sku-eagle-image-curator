---
name: apparel-sku-eagle-image-curator
description: Organize apparel SKU image folders from Chinese request data and Eagle MCP. Use when Codex must match SKU folders to request rows, parse 场景需求 and 模特性别 tags, select Eagle scene images with controlled shortage fallback, move existing root/AIGC images into 其他, and visually curate 上身 images against 平铺图 including hyperlinks, color variants, sets, and coordinated outfits.
---

# Apparel SKU Eagle Image Curator

Use a staged, auditable workflow. Never move files based only on filenames, Excel `版型`, or the most visually prominent flat-lay item.

## Preconditions

- Ask for or identify the `.xlsx` request workbook and target root containing SKU-named subfolders.
- Load the spreadsheet runtime when needed. Use `openpyxl` and Pillow.
- Confirm Eagle is running and its MCP plugin is enabled by calling `get_app_info`.
- Treat network paths as live production data. Generate and inspect plans before applying them.

## Workflow

1. Run `scripts/prepare_batch.py` to create `batch_manifest.json` and contact sheets.
2. Inspect duplicate spreadsheet rows. Select the intended row using populated requirements, request identity, and user context; never silently merge contradictory rows.
3. Parse `场景需求` by splitting on Chinese/English commas, semicolons, slashes, or line breaks. Remove trailing numeric counters from each tag, such as `城市街头 136` -> `城市街头`. Normalize `模特性别` to the exact Eagle gender tag.
4. For every non-empty scene requirement, query Eagle with both `[scene_tag, gender_tag]`. Paginate until all candidates are available.
5. Select Eagle images according to [selection-rules.md](references/selection-rules.md). Record choices and file operations in an execution plan matching [plan-schema.md](references/plan-schema.md).
6. Manually inspect every generated contact-sheet row. Compare all linked flat-lay images with every image in `上身`; write explicit keep/move decisions into the plan.
7. Run `scripts/apply_plan.py` without `--apply` first. Review counts, missing sources, collisions, duplicate Eagle IDs, and invalid destinations.
8. Run it again with `--apply`, then verify and report per-SKU counts, strict selections, cross-SKU reuse count, scene-relaxed count, remaining shortfalls, and the JSON log path.

## Scene Image Rules

- If `场景需求` is empty, do not copy Eagle scene images. Still move existing SKU-root and `AIGC` images to `其他`, and still visually curate `上身`.
- With 1 or 2 distinct scene tags, copy 3 images total; reuse a tag if necessary but choose different scenes.
- With exactly 3 tags, copy one image per tag.
- With more than 3 tags, copy one image per tag. Five tags means five images.
- Start in strict mode: do not reuse an Eagle item across SKUs, and keep the requested scene and gender tags.
- When strict candidates are insufficient after full retrieval and visual filtering, relax only in this order:
  1. Keep the requested scene and exact gender, but allow reuse across different SKUs.
  2. If still insufficient, keep the exact gender and use another scene tag; cross-SKU reuse remains allowed.
- Never relax gender. Never select a back or rear-view image.
- Within one SKU, never reuse the same Eagle item, source path, or visual scene fingerprint, even during shortage fallback.
- Within one SKU, never use the same underlying scene twice. Filename suffix differences, different models, crops, or exports do not make an otherwise identical background/composition a new scene.
- Randomize only among candidates that already satisfy tags and uniqueness constraints. Save a seed or the final IDs so the run is reproducible.

## File Operation Rules

- Create `<SKU>\其他`.
- Move image files directly in the SKU root and image files from `<SKU>\AIGC` into `其他`; do not recursively sweep unrelated subfolders.
- Copy selected Eagle files into the SKU root. Preserve extension and use collision-safe names containing the Eagle item ID.
- Move rejected `上身` images into `其他` with collision-safe names.
- Never overwrite. The executor must fail the plan on duplicate source operations or destination collisions.

## Mandatory Visual Rules For 上身

- Judge product identity visually: silhouette, construction, graphics, trim, pocket/zipper/seam placement, fabric behavior, and coordinated-set relationship.
- Keep the same style in another color.
- A flat-lay cell may contain an embedded image, a file hyperlink, a directory hyperlink, or multiple referenced images. Resolve and inspect all of them.
- If the flat image or any requirement text semantically indicates a set, two-piece, matching set, or coordinated outfit, keep all matching separated components in `上身`, including both top and pants.
- Set/combination semantics override `版型`. Even when `版型` says only `上装`, retain separated trousers and tops when the flat image or requirement clearly represents the full combination.
- Do not infer product scope from only the left thumbnail or the most prominent garment. Review the entire image and all requirement columns.
- Mark ambiguous rows for user review; do not move uncertain images.

## Commands

```powershell
python scripts/prepare_batch.py --excel "D:\path\需求.xlsx" --root "\\server\path\已检查" --sheet "AIGC需求" --output "D:\temp\sku_batch"
python scripts/apply_plan.py --plan "D:\temp\sku_batch\execution_plan.json"
python scripts/apply_plan.py --plan "D:\temp\sku_batch\execution_plan.json" --apply
```

The scripts intentionally do not decide visual matches or Eagle scene identity. Those judgments require MCP retrieval plus direct visual inspection.
