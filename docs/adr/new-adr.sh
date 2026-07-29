#!/usr/bin/env bash
# Create a new ADR from the template.
# Usage: ./scripts/new-adr.sh "Choose FastAPI for backend"

set -euo pipefail

ADR_DIR="${ADR_DIR:-docs/adr}"
TEMPLATE="${ADR_DIR}/0000-template.md"
TITLE="${*:-untitled-decision}"
DATE="$(date -u +%F)"

mkdir -p "$ADR_DIR"

# Determine next number
LAST_NUM=$(ls -1 "$ADR_DIR" 2>/dev/null | grep -E '^[0-9]{4}-' | sort | tail -n1 | cut -d'-' -f1 || true)
if [[ -z "${LAST_NUM}" ]]; then
  NEXT_NUM="0001"
else
  NEXT=$((10#$LAST_NUM + 1))
  NEXT_NUM=$(printf "%04d" "${NEXT}")
fi

# Slugify title
SLUG=$(echo "$TITLE" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/-/g;s/^-+|-+$//g')
OUT="${ADR_DIR}/${NEXT_NUM}-${SLUG}.md"

if [[ ! -f "$TEMPLATE" ]]; then
  echo "Template not found at ${TEMPLATE}"
  exit 1
fi

# Render file from template
sed \
  -e "s/{{NUMBER}}/${NEXT_NUM}/g" \
  -e "s/{{TITLE}}/${TITLE}/g" \
  -e "s/{{DATE}}/${DATE}/g" \
  "$TEMPLATE" > "$OUT"

echo "Created $OUT"
${EDITOR:-true} "$OUT"
