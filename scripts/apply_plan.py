import argparse
import json
import shutil
from pathlib import Path


def inside(path, root):
    try:
        Path(path).resolve().relative_to(Path(root).resolve())
        return True
    except ValueError:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    plan_path = Path(args.plan)
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    root = Path(plan["root"])
    ops = list(plan.get("operations", []))
    for sku, review in plan.get("visual_review", {}).items():
        other = root / sku / "其他"
        for src in review.get("move", []):
            ops.append({"action": "move", "sku": sku, "source": src, "destination": str(other / Path(src).name), "reason": "visual_reject"})
    allow_cross_sku_reuse = bool(plan.get("allow_cross_sku_eagle_reuse"))
    allow_scene_relaxation = bool(plan.get("allow_scene_tag_relaxation"))
    errors, seen_src, seen_dst, eagle_ids, scene_fingerprints = [], set(), set(), set(), set()
    for i, op in enumerate(ops):
        src, dst = Path(op["source"]), Path(op["destination"])
        key_src, key_dst = str(src.resolve()).lower(), str(dst.resolve()).lower()
        sku = str(op.get("sku") or "").lower()
        eid = op.get("eagle_id")
        is_eagle_copy = op.get("action") == "copy" and bool(eid)
        source_key = (sku, key_src) if allow_cross_sku_reuse and is_eagle_copy else key_src
        eagle_key = (sku, eid) if allow_cross_sku_reuse and is_eagle_copy else eid
        scene_fingerprint = op.get("scene_fingerprint")
        scene_key = (sku, str(scene_fingerprint).lower()) if scene_fingerprint else None
        if source_key in seen_src: errors.append(f"op {i}: duplicate source for allowed scope {src}")
        if key_dst in seen_dst or dst.exists(): errors.append(f"op {i}: destination collision {dst}")
        if not src.exists(): errors.append(f"op {i}: missing source {src}")
        if not inside(dst, root): errors.append(f"op {i}: destination outside root {dst}")
        if eid and eagle_key in eagle_ids: errors.append(f"op {i}: duplicate Eagle ID for allowed scope {eid}")
        if scene_key and scene_key in scene_fingerprints: errors.append(f"op {i}: duplicate scene fingerprint within SKU {scene_fingerprint}")
        requested_scene = op.get("requested_scene_tag")
        selected_scene = op.get("scene_tag")
        if requested_scene and selected_scene and requested_scene != selected_scene and not allow_scene_relaxation:
            errors.append(f"op {i}: scene tag relaxation is not enabled ({requested_scene} -> {selected_scene})")
        seen_src.add(source_key); seen_dst.add(key_dst)
        if eid: eagle_ids.add(eagle_key)
        if scene_key: scene_fingerprints.add(scene_key)
    summary = {
        "mode": "apply" if args.apply else "dry-run",
        "operations": len(ops),
        "moves": sum(o["action"] == "move" for o in ops),
        "copies": sum(o["action"] == "copy" for o in ops),
        "allow_cross_sku_eagle_reuse": allow_cross_sku_reuse,
        "allow_scene_tag_relaxation": allow_scene_relaxation,
        "errors": errors,
    }
    if errors:
        print(json.dumps(summary, ensure_ascii=False, indent=2)); raise SystemExit(2)
    completed = []
    if args.apply:
        for op in ops:
            src, dst = Path(op["source"]), Path(op["destination"])
            dst.parent.mkdir(parents=True, exist_ok=True)
            if op["action"] == "move": shutil.move(str(src), str(dst))
            elif op["action"] == "copy": shutil.copy2(src, dst)
            else: raise ValueError(f"Unknown action: {op['action']}")
            completed.append(op)
        log = plan_path.with_name(plan_path.stem + "_applied_log.json")
        log.write_text(json.dumps({**summary, "completed": completed}, ensure_ascii=False, indent=2), encoding="utf-8")
        summary["log"] = str(log)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
