# Eagle Selection Rules

Use exact tag intersection for scene and gender. Retrieve complete item fields including `id`, `tags`, `filePath`, `thumbnailPath`, `name`, and `ext`.

Maintain strict-mode uniqueness sets first:

- `used_item_ids`: absolute across the entire batch.
- `used_scene_fingerprints`: per SKU, based on visual background/composition rather than filename.

Build a candidate contact sheet when filenames or thumbnails suggest variants of the same scene. Treat images as the same scene when architecture, props, camera position, lighting layout, and background geometry are substantially identical, even when the person, crop, export suffix, or extension differs.

Selection order:

1. Filter by exact scene and gender tags.
2. Remove globally used item IDs.
3. Remove same-SKU scene duplicates by visual inspection.
4. Randomly select from the remainder using a recorded seed.
5. If strict candidates are insufficient after full pagination and visual filtering, enter shortage fallback in this order:
   1. Keep the requested scene and exact gender, but allow an Eagle item already used by another SKU.
   2. If still insufficient, keep the exact gender and choose a different scene tag; cross-SKU item reuse remains allowed.
6. Never reuse the same Eagle item, source path, or visual scene fingerprint within one SKU. Never relax gender, and never select a back or rear-view image.

Record `requested_scene_tag`, selected `scene_tag`, `gender_tag`, `scene_relaxed`, `reused_across_skus`, and `scene_fingerprint` for every fallback choice. Enable fallback explicitly in the plan with `allow_cross_sku_eagle_reuse` and `allow_scene_tag_relaxation`.

Before execution, verify every selected source path exists. In strict mode, verify all selected IDs are globally unique. In fallback mode, verify item IDs, source paths, and visual scene fingerprints remain unique within each SKU.
