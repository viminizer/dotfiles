#!/bin/sh
# Only inspect the visible footer. A prompt alone doesn't prove a task is done.
pane_state() {
    tmux capture-pane -p -t "$1" | tail -n 15 | LC_ALL=C awk '
        /esc to interrupt|esc to cancel/ { busy=1 }
        /Yes, proceed|Yes, allow once|Enter to confirm.*Esc to cancel/ { approval=1 }
        /^›|^❯/ { prompt=1 }
        END {
            if (approval) print "1waiting"
            else if (busy) print "2working"
            else if (prompt) print "3idle"
            else print "4unknown"
        }'
}

list_agents() {
    tmux list-panes -a -F '#{pane_id} #{pane_current_command} #{session_name}:#{window_index}.#{pane_index}  #{window_name}  #{b:pane_current_path}  #{pane_title}' |
    while read -r id command label; do
        case "$command" in
            codex|claude) printf '%s %s %-8s %s\n' "$(pane_state "$id")" "$id" "$command" "$label" ;;
        esac
    done | LC_ALL=C sort | awk '{printf "%s %-8s %s\n", $2, substr($1,2), substr($0,index($0,$3))}'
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
