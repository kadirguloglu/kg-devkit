#!/usr/bin/env python3
"""SubagentStop kancası: kg-devkit agent'ı raporunu sözleşmedeki sonuç satırı olmadan bitirirse bir kez geri çevirir.

Reviewer'lar `VERDICT: PASS|FAIL|UNCLEAR`, yazar agent'lar ve tarayıcı testçisi `STATUS: DONE|PARTIAL|BLOCKED` satırıyla
biter (references/review-packet.md). Satır yoksa agent'a tek cümlelik hatırlatma döner ve agent raporu tamamlar.
Döngü olmaz: Claude Code ikinci durmada `stop_hook_active: true` gönderir, o zaman kanca karışmaz. Satırın DEĞERİNİ
denetlemez (yanlış PASS'i yakalamaz); yalnız varlığını zorlar. Danışman agent'a (scope-advisor) karışmaz.

Rapor agent dökümündeki son `SubagentHandback` çağrısından, çağrı yoksa `last_assistant_message` alanından okunur.
Kapatma: KG_REQUIRE_OUTCOME=off. Fail-open: her hata sessizce yutulur, çıkış kodu 0. Yalnız standart kütüphane.
"""
import json
import os
import re
import sys

VERDICT = re.compile(r"\bVERDICT:\s*\**\s*(PASS|FAIL|UNCLEAR)\b")
STATUS = re.compile(r"\bSTATUS:\s*\**\s*(DONE|PARTIAL|BLOCKED)\b")
PREFIXES = ("kg-devkit:", "kg-devkit-aso:", "kg-devkit-seo:")  # ayrı kurulan ASO/SEO plugin'leri de kapsanır
WRITERS = {"backend-developer", "backend-test-developer", "frontend-developer", "frontend-test-developer",
           "mobile-developer",
           "frontend-browser-tester", "devops-engineer", "devops-operator"}

TAIL_BYTES = 512 * 1024  # dökümün yalnız sonu okunur (kanca süre sınırı 5 sn)


def report_text(data):
    """Agent'ın son raporu. Yeni Claude Code sürümlerinde rapor son asistan mesajı değil `SubagentHandback` araç
    çağrısıdır: agent dökümünün sonunda handback varsa o metin döner (önceliklidir), yoksa `last_assistant_message`."""
    last = data.get("last_assistant_message")
    paths = [data.get("agent_transcript_path")]
    session, agent_id = data.get("transcript_path"), data.get("agent_id")
    if isinstance(session, str) and isinstance(agent_id, str) and session.endswith(".jsonl") and agent_id.isalnum():
        paths.append(os.path.join(session[:-6], "subagents", "agent-" + agent_id + ".jsonl"))
    for path in paths:
        if not isinstance(path, str) or not os.path.isfile(path):
            continue
        with open(path, "rb") as f:
            f.seek(max(0, os.path.getsize(path) - TAIL_BYTES))
            lines = f.read().decode("utf-8", "replace").splitlines()
        for line in reversed(lines):
            if "SubagentHandback" not in line:
                continue
            try:
                content = json.loads(line)["message"]["content"]
            except (ValueError, KeyError, TypeError):
                continue
            for block in content if isinstance(content, list) else ():
                if isinstance(block, dict) and block.get("name") == "SubagentHandback":
                    text = (block.get("input") or {}).get("message")
                    if isinstance(text, str):
                        return text
        break
    return last if isinstance(last, str) else None


def missing(agent_type, message):
    """Eksik satır için hatırlatma metni; eksik yoksa veya agent kapsam dışıysa None."""
    if not isinstance(agent_type, str) or not agent_type.startswith(PREFIXES) or not isinstance(message, str):
        return None
    name = agent_type.split(":", 1)[1]
    if name.endswith("-reviewer") and not VERDICT.search(message):
        return ("Your report has no verdict line. Repeat the report and end it with exactly one of: "
                "`VERDICT: PASS`, `VERDICT: FAIL` or `VERDICT: UNCLEAR` (with what is missing).")
    if name in WRITERS and not STATUS.search(message):
        return ("Your report has no status line. Repeat the report and end it with `STATUS: DONE`, `STATUS: PARTIAL` or "
                "`STATUS: BLOCKED` as your definition describes; DONE only if every required check ran and passed.")
    return None


def main():
    try:
        if os.environ.get("KG_REQUIRE_OUTCOME", "").lower() == "off":
            return
        data = json.load(sys.stdin)
        if not isinstance(data, dict) or data.get("stop_hook_active"):
            return
        reason = missing(data.get("agent_type"), report_text(data))
    except Exception:
        return
    if reason:
        print(json.dumps({"decision": "block", "reason": "kg-devkit: " + reason}))


if __name__ == "__main__":
    main()
