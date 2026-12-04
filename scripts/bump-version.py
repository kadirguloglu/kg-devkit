#!/usr/bin/env python3
"""plugins/*/.claude-plugin/plugin.json içindeki ortak sürümü artırır (semver); tüm plugin'ler aynı sürümü taşır.

Kullanım: python3 scripts/bump-version.py [patch|minor|major]   # varsayılan: patch
          python3 scripts/bump-version.py --from-message "<commit mesajı>"
            mesajda [major] -> major, [minor] -> minor, aksi halde patch
Yeni sürümü stdout'a yazar. CHANGELOG.md'deki ilk `## Yayınlanmadı` başlığı varsa `## X.Y.Z – YYYY-MM-DD` olur
(mesajda `(#N)` veya `pull request #N` varsa PR bağlantısı eklenir); yoksa CHANGELOG'a dokunulmaz. Yalnız standart kütüphane.
"""
import datetime
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGINS = sorted(glob.glob(os.path.join(ROOT, "plugins", "*", ".claude-plugin", "plugin.json")))
CHANGELOG = os.path.join(ROOT, "CHANGELOG.md")
UNRELEASED = re.compile(r"^## Yayınlanmadı\b.*$", re.M)


def level_from_message(msg: str) -> str:
    low = msg.lower()
    if "[major]" in low:
        return "major"
    if "[minor]" in low:
        return "minor"
    return "patch"


def bump(version: str, level: str) -> str:
    m = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", version)
    if not m:
        sys.exit(f"Geçersiz sürüm: {version!r} (X.Y.Z bekleniyor)")
    major, minor, patch = map(int, m.groups())
    if level == "major":
        return f"{major + 1}.0.0"
    if level == "minor":
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"


def release_changelog(version: str, message: str, repository: str, today: str) -> bool:
    """İlk 'Yayınlanmadı' başlığını sürüm başlığına çevirir; değişiklik yaptıysa True."""
    if not os.path.exists(CHANGELOG):
        return False
    with open(CHANGELOG, encoding="utf-8") as f:
        text = f.read()
    m = re.search(r"\(#(\d+)\)|pull request #(\d+)", message, re.I)
    heading = f"## {version} – {today}"
    if m and repository:
        n = m.group(1) or m.group(2)
        heading += f" ([#{n}]({repository.rstrip('/')}/pull/{n}))"
    new, count = UNRELEASED.subn(heading, text, count=1)
    if not count:
        return False
    with open(CHANGELOG, "w", encoding="utf-8") as f:
        f.write(new)
    return True


def main(argv):
    message = ""
    if len(argv) == 3 and argv[1] == "--from-message":
        message = argv[2]
        level = level_from_message(message)
    elif len(argv) <= 2 and (argv[1:] or ["patch"])[0] in ("patch", "minor", "major"):
        level = (argv[1:] or ["patch"])[0]
    else:
        sys.exit(__doc__)
    manifests = {}
    for path in PLUGINS:
        with open(path, encoding="utf-8") as f:
            manifests[path] = json.load(f)
    current = {m["version"] for m in manifests.values()}
    if len(current) != 1:
        sys.exit(f"Plugin sürümleri farklı: {sorted(current)}")
    version = bump(current.pop(), level)
    for path, data in manifests.items():
        data["version"] = version
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write("\n")
    repository = next((m.get("repository", "") for m in manifests.values() if m.get("repository")), "")
    release_changelog(version, message, repository, datetime.datetime.now(datetime.timezone.utc).date().isoformat())
    print(version)


if __name__ == "__main__":
    main(sys.argv)
