# Execution Plan Schema

Create UTF-8 JSON with this shape:

```json
{
  "version": 1,
  "root": "\\\\server\\path\\已检查",
  "seed": 20260713,
  "allow_cross_sku_eagle_reuse": true,
  "allow_scene_tag_relaxation": true,
  "operations": [
    {
      "action": "move",
      "sku": "SKU-1",
      "source": "\\\\server\\path\\已检查\\SKU-1\\old.jpg",
      "destination": "\\\\server\\path\\已检查\\SKU-1\\其他\\old.jpg",
      "reason": "existing_root"
    },
    {
      "action": "copy",
      "sku": "SKU-1",
      "source": "D:\\Eagle.library\\images\\abc.jpg",
      "destination": "\\\\server\\path\\已检查\\SKU-1\\abc__EAGLE_ID.jpg",
      "reason": "eagle_scene",
      "eagle_id": "EAGLE_ID",
      "requested_scene_tag": "室内仓库",
      "scene_tag": "城市街头",
      "gender_tag": "男",
      "scene_relaxed": true,
      "reused_across_skus": true,
      "scene_fingerprint": "street-red-wall-camera-a"
    }
  ],
  "visual_review": {
    "SKU-1": {
      "flat_references": ["D:\\requests\\flat.jpg"],
      "keep": ["...\\上身\\matching.jpg"],
      "move": ["...\\上身\\wrong.jpg"],
      "set_or_combination": true,
      "notes": "Keep matching top and pants even though 版型 says 上装."
    }
  }
}
```

Leave both fallback flags false or omit them during the normal strict pass. Set them to true only after complete exact-tag, globally unique retrieval is insufficient. Even when enabled, the executor rejects duplicate Eagle IDs, source paths, and scene fingerprints within the same SKU.

Convert every `visual_review.move` entry into a `move` operation targeting `<SKU>\其他` before applying. Leave ambiguous images in `keep` and explain them in `notes`.
