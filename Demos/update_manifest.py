import hashlib
import json
import os
from datetime import datetime


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    manifest_path = os.path.join(base_dir, "manifest.json")

    old_files = {}
    old_updated_at = None
    if os.path.exists(manifest_path):
        try:
            with open(manifest_path, encoding="utf-8") as f:
                old = json.load(f)
            old_files = {item["filename"]: item for item in old.get("files", [])}
            old_updated_at = old.get("updated_at")
        except (json.JSONDecodeError, KeyError, TypeError):
            pass

    new_files = []
    changed = False

    for name in sorted(os.listdir(base_dir)):
        if not name.lower().endswith(".zip"):
            continue
        path = os.path.join(base_dir, name)
        if not os.path.isfile(path):
            continue

        digest = sha256_of(path)
        size = os.path.getsize(path)
        new_files.append({"filename": name, "sha256": digest, "size": size})

        old = old_files.get(name)
        if not old or old.get("sha256") != digest or old.get("size") != size:
            changed = True

    if set(old_files) != {item["filename"] for item in new_files}:
        changed = True

    time_format = "%Y-%m-%d %H:%M:%S"
    if changed or not old_updated_at:
        updated_at = datetime.now().strftime(time_format)
    else:
        try:
            updated_at = datetime.fromisoformat(old_updated_at).strftime(time_format)
        except ValueError:
            updated_at = old_updated_at

    manifest = {"files": new_files, "updated_at": updated_at}
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(f"共 {len(new_files)} 个 zip 文件")
    print(f"哈希是否变化: {'是' if changed else '否'}")
    print(f"updated_at: {updated_at}")


if __name__ == "__main__":
    main()
