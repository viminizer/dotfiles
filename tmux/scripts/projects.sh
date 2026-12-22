#!/bin/sh
set -eu

# Optional roots file: one absolute directory per line, in addition to ~/dev.
repositories() {
    {
        printf '%s\n' "$HOME/dev"
        roots=${XDG_CONFIG_HOME:-$HOME/.config}/tmux/project-roots
        if [ -r "$roots" ]; then cat "$roots"; fi
    } | while IFS= read -r root || [ -n "$root" ]; do
        [ -d "$root" ] || continue
        fd --hidden --max-depth 5 --prune -E node_modules -E vendor '^\.git$' "$root"
    done | sed 's|/\.git/*$||' | sort -u
}

tab=$(printf '\t')
projects() {
    {
        tmux list-panes -a -F "#{pane_id}$tab#{pane_current_path}$tab#{session_name}:#{window_name}$tab#{pane_active}"
        repositories
    } | awk -F '\t' '
        NF == 4 {
            if (!($2 in pane)) paths[++n]=$2
            if (!($2 in pane) || $4) { pane[$2]=$1; label[$2]=$3 }
            next
        }
        NF == 1 && !($1 in pane) { repos[++m]=$1 }
        END {
            for (i=1;i<=n;i++) {
                path=paths[i]
                print pane[path] "\topen  " path "  [" label[path] "]"
            }
            for (i=1;i<=m;i++) print "-\tnew\t" repos[i]
        }'
}

if [ "${1:-}" = list ]; then projects; exit; fi
choice=$(projects | fzf --reverse --no-multi --delimiter='\t' --with-nth=2.. \
    --bind='ctrl-j:down,ctrl-k:up' --prompt='Project > ' \
    --header='Enter open or resume   Ctrl-J/K move   Esc close') ||
    case $? in 1|130) exit 0 ;; *) exit 1 ;; esac

target=${choice%%[[:space:]]*}
if [ "$target" = - ]; then
    path=${choice#*"$tab"new"$tab"}
    [ -d "$path" ] || exit 1
    name=$(printf '%s' "${path##*/}" | tr '.:' '__')
    base=$name
    i=1
    while tmux has-session -t "=$name" 2>/dev/null; do
        i=$((i+1))
        name=$base-$i
    done
    target=$(tmux new-session -dP -F '#{session_id}' -s "$name" -c "$path" -n editor 'if command -v nvim >/dev/null; then exec nvim; else exec "$SHELL"; fi')
    tmux new-window -d -t "$target:" -c "$path" -n agent 'if command -v codex >/dev/null; then exec codex; else exec "$SHELL"; fi'
    tmux new-window -d -t "$target:" -c "$path" -n shell
fi
tmux switch-client -t "$target"
