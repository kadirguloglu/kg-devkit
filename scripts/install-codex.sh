#!/usr/bin/env bash
# codex/ çıktısını kullanıcı düzeyinde Codex dizinlerine kur.
#   agent'lar -> ~/.codex/agents/<ad>.toml (KOPYA)     skill'ler -> ~/.agents/skills/<ad>/ (sembolik bağ)
# Codex (0.172.0'da denendi) sembolik bağlı agent TOML'unu yüklemez ("agent type is currently not available"),
# bu yüzden agent'lar ilk satırı işaret yorumu olan kopya olarak yazılır. Kopyalar `git pull` ile güncellenmez:
# güncellemeden sonra betiği yeniden çalıştır. Skill dizinleri sembolik bağla çalışır.
# Var olan, bu repoya ait olmayan bir dosya/dizine dokunmaz (atlar ve söyler); bu repoya işaret eden eski agent
# bağlarını kopyaya çevirir.
# Kaldırma: ./scripts/install-codex.sh --uninstall
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
AGENTS_DIR="${KG_CODEX_AGENTS_DIR:-$HOME/.codex/agents}"
SKILLS_DIR="${KG_CODEX_SKILLS_DIR:-$HOME/.agents/skills}"
mode="${1:-install}"

link() { # $1 kaynak, $2 hedef
  if [ "$mode" = "--uninstall" ]; then
    if [ -L "$2" ] && [ "$(readlink "$2")" = "$1" ]; then rm "$2"; echo "kaldırıldı: $2"; fi
    return
  fi
  if [ -L "$2" ] && [ "$(readlink "$2")" = "$1" ]; then echo "güncel: $2"; return; fi
  if [ -e "$2" ] || [ -L "$2" ]; then echo "ATLANDI (var): $2"; return; fi
  ln -s "$1" "$2"; echo "bağlandı: $2"
}

copy_agent() { # $1 kaynak, $2 hedef
  local marker="# kg-devkit install-codex: $1"
  local ours=0
  if [ -L "$2" ] && [ "$(readlink "$2")" = "$1" ]; then ours=1
  elif [ -f "$2" ] && [ ! -L "$2" ] && [ "$(head -n 1 "$2")" = "$marker" ]; then ours=2; fi
  if [ "$mode" = "--uninstall" ]; then
    if [ "$ours" != 0 ]; then rm "$2"; echo "kaldırıldı: $2"; fi
    return
  fi
  if [ "$ours" = 0 ] && { [ -e "$2" ] || [ -L "$2" ]; }; then echo "ATLANDI (var): $2"; return; fi
  local tmp="$2.kg-tmp.$$"
  { printf '%s\n' "$marker"; cat "$1"; } > "$tmp"
  if [ "$ours" = 2 ] && cmp -s "$tmp" "$2"; then rm "$tmp"; echo "güncel: $2"; return; fi
  [ "$ours" = 1 ] && rm "$2"
  mv "$tmp" "$2"
  case "$ours" in 1) echo "bağdan kopyaya çevrildi: $2";; 2) echo "güncellendi: $2";; *) echo "kopyalandı: $2";; esac
}

[ "$mode" = "--uninstall" ] || mkdir -p "$AGENTS_DIR" "$SKILLS_DIR"
for f in "$ROOT"/codex/agents/*.toml; do copy_agent "$f" "$AGENTS_DIR/$(basename "$f")"; done
for d in "$ROOT"/codex/skills/*/; do d="${d%/}"; link "$d" "$SKILLS_DIR/$(basename "$d")"; done
