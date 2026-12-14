#!/bin/bash
# Run one tmux-resurrect save at a time.
# tmux-continuum starts a new save every interval, even when the last one is
# still running. With many panes a save can outlast the interval, saves pile
# up, the machine slows down, and each save gets slower still.

LOCK="${TMPDIR:-/tmp}/tmux-resurrect-save.lock"

if ! mkdir "$LOCK" 2>/dev/null; then
    # Another save holds the lock. Take it over only if that save is gone.
    if kill -0 "$(cat "$LOCK/pid" 2>/dev/null)" 2>/dev/null; then
        exit 0
    fi
    rm -rf "$LOCK"
    mkdir "$LOCK" 2>/dev/null || exit 0
fi
echo $$ > "$LOCK/pid"
trap 'rm -rf "$LOCK"' EXIT

"$HOME/.config/tmux/plugins/tmux-resurrect/scripts/save.sh" "$@"
