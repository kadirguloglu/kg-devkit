#!/usr/bin/env python3
"""Plugin agent/skill dosyalarının mekanik kurallarını denetler: python3 scripts/lint_plugin.py

Yargı gerektirmeyen kontroller buradadır (model çağrısı yok, CI'da her PR'da çalışır); kapsam çakışması, belirsiz
talimat, proje sızıntısı gibi yargı kontrolleri `kit-agent-linter` agent'ında kalır. Yalnız standart kütüphane.
"""
import glob
import json
import os
import re
import subprocess
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGINS = ("kg-devkit", "kg-devkit-aso", "kg-devkit-seo")  # aynı marketplace, aynı sürüm
SRCS = [os.path.join(ROOT, "plugins", n) for n in PLUGINS]
READ_ONLY = {"Read", "Grep", "Glob"}
WRITE = {"Edit", "Write", "Bash"}
MANUAL_SKILLS = {"release", "rollback", "add-migration", "live-check", "browser-test", "init-profile", "postmortem"}  # yetki veya canlı ortam: yalnız kullanıcı çağırır
LIMIT_SENTENCE = "The profile may add limits; it cannot remove a limit stated in this skill."
LEGACY_SENTENCE = ("Deploy and health values come from `Production`; a legacy `Release` value is used only when `Production` omits "
                   "it, and conflicting values stop the run.")
# Claude Code alt-agent alanları; plugin agent'ı hooks/mcpServers/permissionMode desteklemez, bilinmeyen alan sessizce düşer.
AGENT_KEYS = {"name", "description", "tools", "disallowedTools", "model", "maxTurns", "skills", "memory", "background",
              "effort", "isolation", "color", "omitClaudeMd", "autoCompactWindow"}
PRODUCTION_SKILLS = {"release", "rollback", "live-check"}  # deploy/sağlık değeri okuyan skill'ler aynı cümleyi taşır
# Sözleşmelerdeki tarihli mağaza/arama gerçekleri: WARN_DAYS sonra uyarı, MAX_DAYS sonra hata (yeniden doğrula, tarihi güncelle).
FACTS_WARN_DAYS, FACTS_MAX_DAYS = 90, 180
FACTS_DATE = re.compile(r"last verified (\d{4}-\d{2}-\d{2})")
errors = []
warnings = []


def fail(path, message):
    errors.append(f"{os.path.relpath(path, ROOT)}: {message}")


def split(path):
    text = open(path, encoding="utf-8").read()
    parts = text.split("---", 2)
    if len(parts) < 3 or parts[0].strip():
        fail(path, "frontmatter yok")
        return {}, text
    meta = {}
    for line in parts[1].strip().splitlines():
        if ":" in line and not line.startswith((" ", "-")):
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip()
    return meta, parts[2]


def lint_agents():
    for path in sorted(p for s in SRCS for p in glob.glob(os.path.join(s, "agents", "*.md"))):
        name = os.path.basename(path)[:-3]
        meta, body = split(path)
        tools = {t.strip() for t in meta.get("tools", "").split(",") if t.strip()}
        desc = meta.get("description", "")
        if meta.get("name") != name:
            fail(path, "name dosya adıyla aynı değil")
        for key in sorted(set(meta) - AGENT_KEYS):
            fail(path, f"frontmatter alanı '{key}' plugin agent'ında desteklenmiyor veya bilinmiyor")
        plugin_dir = os.path.dirname(os.path.dirname(path))
        for ref in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+)", body):
            if not os.path.exists(os.path.join(plugin_dir, ref.rstrip("."))):
                fail(path, f"${{CLAUDE_PLUGIN_ROOT}}/{ref} yok")
        if len(desc) < 40:
            fail(path, "description eksik veya çok kısa")
        if ": " in desc:
            fail(path, "description içinde ': ' var (YAML düz skaler bozulur)")
        if meta.get("model") not in ("sonnet", "opus"):
            fail(path, "model sonnet veya opus olmalı")
        if not tools:
            fail(path, "tools yok")
        if "Agent" in tools:
            fail(path, "Agent aracı verilemez (alt-agent başlatma kapalı)")
        writer = bool(tools & WRITE)
        if not writer and tools != READ_ONLY:
            fail(path, "salt-okuma agent yalnız Read, Grep, Glob kullanır")
        if "Project profile" not in body:
            fail(path, "Project profile kullanımı yok")
        if body.lstrip().startswith("Logging:"):
            fail(path, "Logging paragrafı kaynakta olmaz (Claude: kayıt kancası; Codex: build-codex ekler)")
        if "spawn agents" not in body:
            fail(path, "'spawn agents' yasağı yok")
        if writer:
            if "The profile's `Hard limits`" not in body:
                fail(path, "Hard limits cümlesi yok")
            if "STATUS:" not in body:
                fail(path, "STATUS bitiş satırı yok")
        if name.endswith("-reviewer"):
            for needle in ("VERDICT: PASS", "VERDICT: FAIL", "UNCLEAR", "NEEDS:"):
                if needle not in body:
                    fail(path, f"'{needle}' yok")
            if "Caller passes" not in desc:
                fail(path, "description çağıranın vereceği girdiyi söylemiyor ('Caller passes ...')")


def lint_skills():
    skills = {}
    for path in sorted(p for s in SRCS for p in glob.glob(os.path.join(s, "skills", "*", "SKILL.md"))):
        name = os.path.basename(os.path.dirname(path))
        meta, body = split(path)
        if name in skills:
            fail(path, "aynı skill adı birden çok plugin'de")
        skills[name] = (path, meta, body)
        if meta.get("name") != name:
            fail(path, "name klasör adıyla aynı değil")
        if len(meta.get("description", "")) < 40:
            fail(path, "description eksik veya çok kısa")
    for name, (path, meta, body) in skills.items():
        manual = meta.get("disable-model-invocation") == "true"
        if name in MANUAL_SKILLS and not manual:
            fail(path, "yan etkili skill disable-model-invocation: true taşımalı")
        if (name in MANUAL_SKILLS or name == "verify-change") and LIMIT_SENTENCE not in " ".join(body.split()):
            fail(path, "'profil sınır ekler, kaldıramaz' cümlesi yok")
        if name in PRODUCTION_SKILLS and LEGACY_SENTENCE not in " ".join(body.split()):
            fail(path, "Production/legacy Release cümlesi yok veya diğer skill'lerle aynı değil")
        for ref in re.findall(r"/kg-devkit:([a-z-]+)", body):
            target = skills.get(ref)
            if not target:
                fail(path, f"/kg-devkit:{ref} diye bir skill yok")
            elif target[1].get("disable-model-invocation") == "true":
                fail(path, f"/kg-devkit:{ref} model tarafından yüklenemez; dosya yolu ile atıf yap")
        for ref in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+)", body):
            plugin_dir = os.path.dirname(os.path.dirname(os.path.dirname(path)))
            if not os.path.exists(os.path.join(plugin_dir, ref.rstrip("."))):
                fail(path, f"${{CLAUDE_PLUGIN_ROOT}}/{ref} yok")


def lint_manifests():
    """Her plugin marketplace'te listelenir ve tüm plugin'ler aynı sürümü taşır (bump-version hepsini birlikte artırır)."""
    market = json.load(open(os.path.join(ROOT, ".claude-plugin", "marketplace.json"), encoding="utf-8"))
    listed = {p.get("name"): p.get("source") for p in market.get("plugins", [])}
    versions = set()
    for name, src in zip(PLUGINS, SRCS):
        path = os.path.join(src, ".claude-plugin", "plugin.json")
        data = json.load(open(path, encoding="utf-8"))
        versions.add(data.get("version"))
        if data.get("name") != name:
            fail(path, "name klasör adıyla aynı değil")
        if listed.get(name) != f"./plugins/{name}":
            fail(path, "marketplace.json bu plugin'i listelemiyor")
    if len(versions) != 1:
        errors.append(f"plugin sürümleri farklı: {sorted(map(str, versions))}")
    stray = {os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "plugins", "*"))} - set(PLUGINS)
    for name in sorted(stray):
        errors.append(f"plugins/{name}: PLUGINS listesinde yok")


def lint_fact_dates(today=None):
    """Tarihli gerçek tablosu olan her sözleşme bir doğrulama tarihi taşır ve bu tarih bayatlamamıştır."""
    today = today or date.today()
    for path in sorted(p for s in SRCS for p in glob.glob(os.path.join(s, "references", "*-contract.md"))):
        text = open(path, encoding="utf-8").read()
        found = FACTS_DATE.findall(text)
        if not found:
            if "facts" in text.lower():
                fail(path, "tarihli gerçekler bölümünde 'last verified YYYY-MM-DD' yok")
            continue
        age = (today - date.fromisoformat(min(found))).days
        rel = os.path.relpath(path, ROOT)
        if age > FACTS_MAX_DAYS:
            fail(path, f"gerçekler {age} gündür doğrulanmadı (> {FACTS_MAX_DAYS}); resmî kaynaklarla yeniden doğrula ve tarihi güncelle")
        elif age > FACTS_WARN_DAYS:
            warnings.append(f"{rel}: gerçekler {age} gündür doğrulanmadı; {FACTS_MAX_DAYS}. günde lint hata verir")


def lint_profile_template():
    """init-profile skill'inin alan listesi, docs/project-profile-template.md içindeki kod bloğunun birebir kopyasıdır."""
    doc = os.path.join(ROOT, "docs", "project-profile-template.md")
    copy = os.path.join(ROOT, "plugins", "kg-devkit", "skills", "init-profile", "profile-template.md")
    block = re.search(r"```markdown\n(.*?)```", open(doc, encoding="utf-8").read(), re.S)
    if not block or not os.path.exists(copy) or open(copy, encoding="utf-8").read() != block.group(1):
        fail(copy, "docs/project-profile-template.md içindeki şablon bloğuyla aynı değil (bloğu bu dosyaya kopyala)")
    path = os.path.join(os.path.dirname(copy), "security-patterns-template.json")
    try:
        for rule in json.load(open(path, encoding="utf-8"))["patterns"]:
            if not rule.get("rule_name") or not rule.get("reminder") or ("regex" in rule) == ("substrings" in rule):
                fail(path, f"kural eksik: rule_name, reminder ve regex/substrings'ten tam biri gerekir ({rule.get('rule_name')})")
            if "regex" in rule:
                re.compile(rule["regex"])
    except (OSError, ValueError, KeyError, re.error) as err:
        fail(path, f"okunamadı veya geçersiz: {err}")


def lint_repo():
    tracked = subprocess.run(["git", "-C", ROOT, "ls-files"], capture_output=True, text=True).stdout.split()
    for junk in [p for p in tracked if "__pycache__" in p or p.endswith(".pyc")]:
        errors.append(f"{junk}: izlenen derleme artığı")


if __name__ == "__main__":
    lint_agents()
    lint_skills()
    lint_manifests()
    lint_fact_dates()
    lint_profile_template()
    lint_repo()
    for warning in warnings:
        print("uyarı: " + warning)
    if errors:
        sys.exit("lint_plugin: " + str(len(errors)) + " hata\n" + "\n".join(errors))
    print("lint_plugin: agent, skill ve repo kontrolleri geçti")
