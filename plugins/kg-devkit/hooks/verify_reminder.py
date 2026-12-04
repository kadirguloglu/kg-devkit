#!/usr/bin/env python3
"""Stop kancası: ana oturum repoda dosya değiştirip `verify-change` çalıştırmadan durursa bir kez hatırlatır.

Gerekçe: `verify-change` model-çağrılabilir ve açıklaması "Use proactively" der; yine de denemelerde (docs/analysis/13,
S-02) ve gerçek transkriptlerde model onu kendiliğinden çağırmadı. Kanca transkripti okur: son `verify-change`
çağrısından (Skill aracı veya `/…verify-change` komutu) sonra proje dizini içinde `Edit`/`Write`/`MultiEdit`/
`NotebookEdit` varsa ve bu düzenleme kümesi için daha önce hatırlatılmadıysa `decision: block` ile modelden ya skill'i
çalıştırmasını ya da neden çalıştırmadığını tek satırla söyleyip durmasını ister.

Döngü olmaz: `stop_hook_active` gelince karışmaz; aynı son düzenleme için ikinci kez hatırlatmaz (durum dosyası).
Görmez: Bash ile yapılan değişiklikler (sed, betik), alt-agent'ların düzenlemeleri, proje dizini dışındaki dosyalar.
Git deposu olmayan dizinde çalışmaz.

Kapatma: KG_VERIFY_REMINDER=off. Fail-open: her hata sessizce yutulur, çıkış kodu 0. Yalnız standart kütüphane.
Kullanım: verify_reminder.py [durum_dizini]  (stdin: Stop kancası JSON'u)
"""
import json
import os
import sys
import tempfile

EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
STATE_FILE = "verify-reminder.json"
MAX_SESSIONS = 200  # durum dosyası sınırsız büyümesin


def inside(path, root):
    try:
        path = os.path.realpath(path if os.path.isabs(path) else os.path.join(root, path))
        root = os.path.realpath(root)
    except (TypeError, ValueError):
        return False
    return path == root or path.startswith(root.rstrip(os.sep) + os.sep)


def is_verify_command(text):
    return "<command-name>" in text and "verify-change</command-name>" in text


def scan(lines, root):
    """Son verify-change'den sonraki proje içi düzenlemeler: (son düzenlemenin tool_use id'si, dosya yolları)."""
    last_id, files = None, []
    for line in lines:
        if '"tool_use"' not in line and "command-name" not in line:
            continue
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if not isinstance(entry, dict) or entry.get("isSidechain"):
            continue
        content = (entry.get("message") or {}).get("content")
        if isinstance(content, str):
            content = [{"type": "text", "text": content}]
        if not isinstance(content, list):
            continue
        for block in content:
            if not isinstance(block, dict):
                continue
            if block.get("type") == "text" and entry.get("type") == "user" and is_verify_command(block.get("text", "")):
                last_id, files = None, []
            if block.get("type") != "tool_use":
                continue
            name, args = block.get("name"), block.get("input") or {}
            if name == "Skill" and str(args.get("skill", "")).split(":")[-1] == "verify-change":
                last_id, files = None, []
            elif name in EDIT_TOOLS:
                path = args.get("file_path") or args.get("notebook_path")
                if isinstance(path, str) and inside(path, root):
                    last_id = block.get("id") or line[:64]
                    rel = os.path.relpath(os.path.realpath(path), os.path.realpath(root))
                    if rel not in files:
                        files.append(rel)
    return last_id, files


def in_git_repo(path):
    path = os.path.realpath(path)
    while True:
        if os.path.exists(os.path.join(path, ".git")):
            return True
        parent = os.path.dirname(path)
        if parent == path:
            return False
        path = parent


def load_state(path):
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save_state(path, state):
    if len(state) > MAX_SESSIONS:
        for key in list(state)[: len(state) - MAX_SESSIONS]:
            del state[key]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(state, fh)
    os.replace(tmp, path)


def message(files):
    shown = ", ".join(f"`{f}`" for f in files[:5]) + (f" and {len(files) - 5} more" if len(files) > 5 else "")
    return ("kg-devkit: you changed files in this repository since the last verify-change run (" + shown + "). "
            "If the change is finished, run the `kg-devkit:verify-change` skill now, before telling the user it is done. "
            "If the work is not finished yet, the user asked you not to verify, or the edit is trivial (a typo, a comment), "
            "say that in one short line and stop. This reminder is not repeated for these edits.")


def main():
    try:
        if os.environ.get("KG_VERIFY_REMINDER", "").lower() == "off":
            return
        data = json.load(sys.stdin)
        if not isinstance(data, dict) or data.get("stop_hook_active"):
            return
        transcript = data.get("transcript_path")
        root = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd()
        if not isinstance(transcript, str) or not os.path.isfile(transcript) or not in_git_repo(root):
            return
        with open(transcript, encoding="utf-8", errors="replace") as fh:
            last_id, files = scan(fh, root)
        if not last_id:
            return
        state_dir = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] else os.path.join(tempfile.gettempdir(), "kg-devkit")
        state_path = os.path.join(state_dir, STATE_FILE)
        state = load_state(state_path)
        session = str(data.get("session_id") or transcript)
        if state.get(session) == last_id:
            return
        state.pop(session, None)
        state[session] = last_id
        save_state(state_path, state)
    except Exception:
        return
    print(json.dumps({"decision": "block", "reason": message(files)}))


if __name__ == "__main__":
    main()
