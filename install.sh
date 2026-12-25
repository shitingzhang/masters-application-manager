#!/usr/bin/env bash
set -euo pipefail

skill=masters-application-manager
repo=https://github.com/shitingzhang/masters-application-manager.git
repo_pattern='^(https://github\.com/|git@github\.com:|ssh://git@github\.com/)shitingzhang/masters-application-manager(\.git)?/?$'

if ! command -v git >/dev/null 2>&1; then
    printf 'Error: Git is required. Install Git and try again.\n' >&2
    exit 1
fi

targets=()
for client in agents claude qwen; do
    target="$HOME/.$client/skills/$skill"
    targets+=("$target")
    mkdir -p "$(dirname "$target")"

    if [[ ! -L "$target" && -e "$target/.git" ]] &&
        [[ "$(git -C "$target" rev-parse --is-inside-work-tree 2>/dev/null)" == true ]] &&
        origin=$(git -C "$target" config --local --get remote.origin.url 2>/dev/null) &&
        [[ "$origin" =~ $repo_pattern ]]; then
        printf 'Updating %s\n' "$target"
        git -C "$target" pull --ff-only
        continue
    fi

    # git clone can reuse an empty directory, including when it already exists.
    if [[ -L "$target" || -e "$target" ]]; then
        if [[ -L "$target" || ! -d "$target" || -n "$(find "$target" -mindepth 1 -maxdepth 1 -print -quit)" ]]; then
            stamp=$(date -u +%Y%m%dT%H%M%SZ)
            backup="$target.$stamp.bak"
            suffix=0
            while [[ -e "$backup" || -L "$backup" ]]; do
                suffix=$((suffix + 1))
                backup="$target.$stamp.$suffix.bak"
            done
            mv "$target" "$backup"
            printf 'Backed up %s to %s\n' "$target" "$backup"
        fi
    fi

    printf 'Installing to %s\n' "$target"
    git clone -- "$repo" "$target"
done

failed=0
for target in "${targets[@]}"; do
    manifest="$target/SKILL.md"
    if [[ ! -f "$manifest" ]] || ! awk -v skill="$skill" '
        { sub(/\r$/, "") }
        NR == 1 { if ($0 !~ /^---[ \t]*$/) exit; next }
        /^---[ \t]*$/ { closed = 1; exit }
        /^name[ \t]*:/ {
            names++
            sub(/^name[ \t]*:[ \t]*/, "")
            sub(/[ \t]+$/, "")
            valid = ($0 == skill)
        }
        END { exit !(closed && names == 1 && valid) }
    ' "$manifest"; then
        printf 'Error: %s must have name: %s in its opening frontmatter.\n' "$manifest" "$skill" >&2
        failed=1
    fi
done
if (( failed )); then
    exit 1
fi

printf 'Installed and verified:\n'
printf '  %s\n' "${targets[@]}"
