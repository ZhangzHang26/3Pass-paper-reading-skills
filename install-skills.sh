#!/usr/bin/env bash
set -euo pipefail

TARGET_DIR="${HOME}/.agents/skills"
FORCE=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target)
      TARGET_DIR="$2"
      shift 2
      ;;
    --force)
      FORCE=1
      shift
      ;;
    -h|--help)
      echo "Usage: ./install-skills.sh [--target DIR] [--force]"
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      exit 1
      ;;
  esac
done

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_SKILLS="${SCRIPT_DIR}/skills"

if [[ ! -d "${REPO_SKILLS}" ]]; then
  echo "Skills directory not found: ${REPO_SKILLS}" >&2
  exit 1
fi

mkdir -p "${TARGET_DIR}"

for skill_path in "${REPO_SKILLS}"/*; do
  [[ -d "${skill_path}" ]] || continue
  skill_name="$(basename "${skill_path}")"
  dst="${TARGET_DIR}/${skill_name}"

  if [[ -e "${dst}" ]]; then
    if [[ "${FORCE}" -ne 1 ]]; then
      read -r -p "Skill '${skill_name}' exists at ${dst}. Overwrite? [y/N] " ans
      if [[ ! "${ans}" =~ ^[Yy]$ ]]; then
        echo "Skipped: ${skill_name}"
        continue
      fi
    fi
    rm -rf "${dst}"
  fi

  cp -R "${skill_path}" "${dst}"
  echo "Installed: ${skill_name} -> ${dst}"
done
