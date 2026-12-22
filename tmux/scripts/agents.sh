#!/bin/sh
list_agents() {
    # Batch captures in one tmux client. Plain captures strip ESC, so it
    # separates pane records without matching ordinary terminal text.
    sep=$(printf '\033')
    tmux list-panes -a -F '#{pane_id} #{pane_current_command}' | {
        set --
        while read -r id command; do
            case "$command" in
                codex|claude)
                    set -- "$@" display-message -p -t "$id" \
                        "$sep#{pane_id} #{p8:pane_current_command} #{session_name}:#{window_index}.#{pane_index}  #{window_name}  #{b:pane_current_path}  #{pane_title}" \; \
                        capture-pane -p -t "$id" \;
                    ;;
            esac
        done
        if [ "$#" -gt 0 ]; then tmux "$@"; fi
    } | LC_ALL=C awk -v RS='\033' -v FS='\n' '
        NF {
            # First field is the label. Check only the last 15 visible lines.
            state="4unknown"
            for (i=NF-1; i>1 && i>=NF-15; i--) {
                if ($i ~ /Yes, proceed|Yes, allow once|Enter to confirm.*Esc to cancel/) {
                    state="1waiting"
                    break
                }
                if ($i ~ /esc to interrupt|esc to cancel/) state="2working"
                if (state=="4unknown" && $i ~ /^›|^❯/) state="3idle"
            }
            sub(/[[:blank:]]+$/, "", $1)
            print state, $1
        }
    ' | LC_ALL=C sort | awk '{printf "%s %-8s %s\n", $2, substr($1,2), substr($0,index($0,$3))}'
}

case ${1:-dashboard} in
    list) list_agents; exit ;;
    dashboard) ;;
    *) exit 2 ;;
esac

export AGENT_SCRIPT="$0"
choice=$(list_agents | fzf --reverse --no-multi --with-nth=2.. \
    --header='Agents   Enter jump   Ctrl-R refresh   Esc close' \
    --bind='ctrl-r:reload("$AGENT_SCRIPT" list)' \
    --preview='tmux capture-pane -p -t {1}' --preview-window='down:45%:wrap:follow') ||
    case $? in 1|130) exit 0 ;; *) exit 1 ;; esac
[ -n "$choice" ] || exit 0
tmux switch-client -t "${choice%% *}"
