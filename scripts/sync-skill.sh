#!/usr/bin/env bash
# sync-skill.sh — distribui a Skill canônica `refactor-arch` para os projetos espelho
# e garante que todas as cópias sejam idênticas (byte a byte).
#
# Fonte oficial (única editável):
#   code-smells-project/.claude/skills/refactor-arch/
# Espelhos:
#   ecommerce-api-legacy/.claude/skills/refactor-arch/
#   task-manager-api/.claude/skills/refactor-arch/
#
# Uso:
#   scripts/sync-skill.sh            # sincroniza os espelhos a partir da fonte oficial e verifica
#   scripts/sync-skill.sh --check    # só verifica se os espelhos estão idênticos à fonte (não altera nada)
#   scripts/sync-skill.sh --force    # sincroniza mesmo que um espelho tenha sido editado diretamente
#
# Proteção: a cada sincronização, um manifesto SHA-256 de cada espelho é salvo em
# scripts/.skill-sync/. Se um espelho tiver sido modificado depois disso (edição direta,
# fora da fonte oficial), a sincronização é recusada para não descartar o ajuste em silêncio.
#
# Variável opcional: SKILL_SYNC_ROOT — raiz do repositório (padrão: diretório pai deste script).

set -euo pipefail
export LC_ALL=C

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="${SKILL_SYNC_ROOT:-$(cd "$SCRIPT_DIR/.." && pwd)}"
SKILL_REL=".claude/skills/refactor-arch"
CANON_PROJECT="code-smells-project"
MIRROR_PROJECTS=("ecommerce-api-legacy" "task-manager-api")
CANON="$ROOT/$CANON_PROJECT/$SKILL_REL"
STATE_DIR="$ROOT/scripts/.skill-sync"

MODE="sync"
case "${1:-}" in
  "") ;;
  --check) MODE="check" ;;
  --force) MODE="force" ;;
  -h|--help) sed -n '2,22p' "$0"; exit 0 ;;
  *) echo "Opção desconhecida: $1 (use --check, --force ou --help)" >&2; exit 2 ;;
esac

# Lista "sha256  caminho-relativo" de todos os arquivos de um diretório, em ordem estável.
tree_manifest() {
  ( cd "$1" && find . -type f -print0 | sort -z | xargs -0 sha256sum )
}

[[ -f "$CANON/SKILL.md" ]] || { echo "ERRO: fonte oficial não encontrada em $CANON" >&2; exit 1; }
CANON_MANIFEST="$(tree_manifest "$CANON")"
CANON_COUNT="$(printf '%s\n' "$CANON_MANIFEST" | wc -l | tr -d ' ')"
echo "Fonte oficial: $CANON_PROJECT/$SKILL_REL ($CANON_COUNT arquivos)"

status=0

for project in "${MIRROR_PROJECTS[@]}"; do
  [[ -d "$ROOT/$project" ]] || { echo "ERRO: projeto $project não encontrado em $ROOT" >&2; status=1; continue; }
  mirror="$ROOT/$project/$SKILL_REL"
  state_file="$STATE_DIR/$project.sha256"

  if [[ "$MODE" == "check" ]]; then
    if [[ ! -d "$mirror" ]]; then
      echo "  ✗ $project: espelho ausente"; status=1
    elif [[ "$(tree_manifest "$mirror")" == "$CANON_MANIFEST" ]]; then
      echo "  ✓ $project: idêntico à fonte oficial"
    else
      echo "  ✗ $project: diverge da fonte oficial"; status=1
      diff <(printf '%s\n' "$CANON_MANIFEST") <(tree_manifest "$mirror") | sed 's/^/      /' || true
    fi
    continue
  fi

  # Proteção contra edição direta em espelho.
  if [[ -d "$mirror" && "$MODE" != "force" ]]; then
    current="$(tree_manifest "$mirror")"
    if [[ -f "$state_file" ]]; then
      if [[ "$current" != "$(cat "$state_file")" ]]; then
        echo "  ✗ $project: o espelho foi editado diretamente desde a última sincronização." >&2
        echo "    Leve o ajuste para a fonte oficial ($CANON_PROJECT) ou rode com --force para descartá-lo." >&2
        status=1; continue
      fi
    elif [[ "$current" != "$CANON_MANIFEST" ]]; then
      echo "  ✗ $project: já existe um espelho de origem desconhecida e diferente da fonte oficial." >&2
      echo "    Revise-o e rode com --force para substituí-lo." >&2
      status=1; continue
    fi
  fi

  # Substitui apenas o diretório do espelho da Skill (nada mais do projeto é tocado).
  mkdir -p "$(dirname "$mirror")"
  rm -rf "$mirror"
  cp -R "$CANON" "$mirror"

  mirror_manifest="$(tree_manifest "$mirror")"
  if [[ "$mirror_manifest" == "$CANON_MANIFEST" ]]; then
    mkdir -p "$STATE_DIR"
    printf '%s\n' "$mirror_manifest" > "$state_file"
    echo "  ✓ $project: sincronizado e verificado ($CANON_COUNT arquivos)"
  else
    echo "  ✗ $project: cópia não ficou idêntica à fonte oficial" >&2
    status=1
  fi
done

if [[ $status -eq 0 ]]; then
  echo "OK: todas as cópias da Skill estão idênticas à fonte oficial."
else
  echo "FALHA: veja as mensagens acima." >&2
fi
exit $status
