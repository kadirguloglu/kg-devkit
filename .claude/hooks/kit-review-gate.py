#!/usr/bin/env python3
"""Stop kancası: kit kaynakları değiştiyse bakım agent'larının çalışmasını ister.

- plugins/kg-devkit*/agents/** veya codex/agents/** değiştiyse -> kit-agent-linter
- agent, skill, kural, kanca, betik, workflow, doküman veya README değiştiyse -> kit-doc-sync
- agent, skill, kanca, kural, profil şablonu veya agent-requirements değiştiyse -> kit-prompt-sync
- plugin kaynağı, kural, betik veya workflow değiştiyse ve CHANGELOG.md son çalıştırmadan beri değişmediyse -> kit-release-notes

Her agent için ayrı bir özet tutulur (.git/kit-review-gate/state.json). Özet yalnız o agent'ın baktığı klasörlerdeki dosyaların
içeriğinden hesaplanır; dal, origin/main veya commit geçmişine bağlı değildir: commit atmak, dal ilerlemesi veya kanca betiğini
düzenlemek tetiklemez, yalnız ilgili dosyaların içeriği değişince o agent bir kez daha istenir. Özet yoksa (yeni klon) başlangıç
olarak HEAD'deki commit'li içerik kabul edilir; böylece yalnız commit'lenmemiş/izlenmeyen değişiklikler ilk durdurmayı tetikler.
Özet başka bir oturumda kaydedildiyse ve o zamandan beri HEAD'e gelen commit'lerin hepsi zaten bir uzak dalda bulunuyorsa
(pull/merge ile gelen, bakım agent'larının PR'ında zaten çalıştığı iş), başlangıç yine HEAD'deki içerik olur. Aynı oturumda
atılan commit'ler (push edilmiş olsalar da) bu istisnaya girmez. `plugin.json` dosyalarındaki yalnız `version` değişikliği
(sürüm botu) özete girmez.
Salt-okuma git komutları dışında bir şey çalıştırmaz; hata olursa sessizce izin verir.
"""
import hashlib, json, os, re, subprocess, sys

LINT = ("plugins/kg-devkit/agents/", "plugins/kg-devkit-aso/agents/", "plugins/kg-devkit-seo/agents/", "codex/agents/")
SRC = ("plugins/", "rules/", "scripts/", ".github/workflows/")
DOCS = SRC + ("docs/", ".claude/agents/", "README.md", "CHANGELOG.md")
REQ = ("plugins/kg-devkit/", "plugins/kg-devkit-aso/", "plugins/kg-devkit-seo/", "rules/", "docs/project-profile-template.md", "docs/agent-requirements.md")
CHANGELOG = "CHANGELOG.md"


def git(*args, raw=False):
    out = subprocess.run(["git", *args], capture_output=True, check=True).stdout
    return out if raw else out.decode()


def digests(paths, read):
    def one(sel):
        h = hashlib.sha256()
        for f in sorted(p for p in paths if sel(p)):
            h.update(f.encode())
            try:
                data = read(f)
                if f.endswith(".claude-plugin/plugin.json"):  # sürüm botunun tek satırlık artışı değişiklik sayılmaz
                    data = re.sub(rb'"version"\s*:\s*"[^"]*"', b'"version"', data)
                h.update(data)
            except Exception:
                h.update(b"<yok>")
        return h.hexdigest()[:24]

    return {
        "lint": one(lambda p: p.startswith(LINT)),
        "docs": one(lambda p: p.startswith(DOCS) and p != CHANGELOG),
        "req": one(lambda p: p.startswith(REQ)),
        "src": one(lambda p: p.startswith(SRC)),
        "changelog": one(lambda p: p == CHANGELOG),
    }


KEYS = ("lint", "docs", "req", "src", "changelog")


def committed():
    head = set(git("ls-tree", "-r", "--name-only", "HEAD").split())
    return digests(head, lambda f: git("show", "HEAD:" + f, raw=True))


def only_remote_commits(old_head):
    """old_head..HEAD boş değilse ve hepsi bir uzak dalda varsa True."""
    new = git("rev-list", old_head + "..HEAD").split()
    return bool(new) and not git("rev-list", old_head + "..HEAD", "--not", "--remotes").split()


def main():
    try:
        session = json.load(sys.stdin).get("session_id")
    except Exception:
        session = None
    try:
        os.chdir(git("rev-parse", "--show-toplevel").strip())
        work = set(git("ls-files").split()) | set(git("ls-files", "--others", "--exclude-standard").split())
        cur = digests(work, lambda f: open(f, "rb").read())

        state_dir = os.path.join(git("rev-parse", "--git-dir").strip(), "kit-review-gate")
        state_file = os.path.join(state_dir, "state.json")
        head = git("rev-parse", "HEAD").strip()
        try:
            saved = json.load(open(state_file))
            old = {k: saved[k] for k in KEYS if k in saved}
            prev_session, prev_head = saved.get("_session"), saved.get("_head")
            if (session and prev_session and prev_session != session and prev_head and prev_head != head
                    and only_remote_commits(prev_head)):
                old = committed()
        except Exception:
            saved = None
            old = committed()

        want = []
        if cur["lint"] != old["lint"]:
            want.append("`kit-agent-linter` (agent dosyaları değişti)")
        if cur["docs"] != old["docs"]:
            want.append("`kit-doc-sync` (README/doküman kaynakla uyumlu mu)")
        if cur["req"] != old.get("req"):
            want.append("`kit-prompt-sync` (profil gereksinimi değişmiş olabilir; docs/prompts altındaki iki prompt'u günceller)")
        if cur["src"] != old["src"] and cur["changelog"] == old["changelog"]:
            want.append("`kit-release-notes` (kaynak değişti ama CHANGELOG.md güncellenmedi; sürüm notu taslağı ve [minor]/[major] önerisi için)")

        new_state = dict(cur, _session=session, _head=head)
        if new_state != saved:
            os.makedirs(state_dir, exist_ok=True)
            json.dump(new_state, open(state_file, "w"))
        if not want:
            return
    except Exception:
        return
    reason = ("Kit kaynakları değişti; bitirmeden önce şu bakım agent'larını Agent aracıyla çalıştır ve bulguları raporla/düzelt: "
              + " ve ".join(want) + ". Hedef olarak bu değişiklik kümesini ver. Zaten çalıştırdıysan sonucu özetleyip bitir.")
    print(json.dumps({"decision": "block", "reason": reason}, ensure_ascii=False))


if __name__ == "__main__":
    main()
