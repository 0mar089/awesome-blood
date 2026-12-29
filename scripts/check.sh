#!/usr/bin/env bash
# Type-check listed projects with the `blood` on PATH. Prints repo, commit and result; changes nothing in this repo.
# It downloads and compiles other people's code, so run it in a container or a spare machine.
# Usage: scripts/check.sh [owner/repo ...]   (default: every project with a package folder)
set -u
export BLOOD_TOOLCHAIN=local GIT_TERMINAL_PROMPT=0
root=$(cd "$(dirname "$0")/.." && pwd)
work=$(mktemp -d)
echo "$(blood --version), clones in $work"

check() { # 0 pass, 1 refused, 2 timed out. A refusal is tried twice, in case a download failed.
    local code
    for _ in 1 2; do
        timeout "${LIMIT:-60}" blood check >"$1" 2>&1 </dev/null
        code=$?
        [ "$code" = 0 ] && return 0
        [ "$code" = 124 ] && return 2
        grep -q 'run blood pkg update' "$1" && return 1
    done
    return 1
}

while IFS=$'\t' read -r -u 3 _ repo package _ _ _; do
    [ "$repo" = repo ] && continue
    [ "$package" = - ] && continue
    if [ $# -gt 0 ]; then case " $* " in *" $repo "*) ;; *) continue ;; esac; fi
    dir="$work/${repo//\//__}"
    if ! timeout 120 git clone -q --depth 1 --filter=blob:limit=1m "https://github.com/$repo" "$dir"; then
        echo "$repo - clone-failed"
        continue
    fi
    commit=$(git -C "$dir" rev-parse --short=12 HEAD)
    cd "$dir/$package" || { echo "$repo $commit no-such-package"; continue; }
    check "$dir.log"; code=$?
    if [ $code = 0 ]; then result=pass
    elif [ $code = 2 ]; then result=timed-out
    elif grep -q 'run blood pkg update' "$dir.log"; then
        # The project pins Blood's own packages to an older release. Move the pins, then look at the code itself.
        if timeout 60 blood pkg update >/dev/null 2>&1 </dev/null; then
            check "$dir.log"; code=$?
            case $code in 0) result=update ;; 2) result=timed-out ;; *) result=older ;; esac
        else result=update-failed; fi
    else result=older; fi
    echo "$repo $commit $result"
    cd "$root" || exit 1
done 3<"$root/projects.tsv"
