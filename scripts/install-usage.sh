#!/bin/sh
# Install or update the optional usage row on Linux and macOS.
set -eu
plugin_dir=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
command -v python3 >/dev/null 2>&1 || { echo 'Install Python 3 first (Mac: brew install python).'; exit 1; }
mkdir -p "$HOME/.local/bin" "$HOME/.config/tmux"
cp "$plugin_dir/scripts/subscription-usage.py" "$HOME/.local/bin/tmux-subscription-usage.py"
cat > "$HOME/.config/tmux/launchbar-usage.conf" <<'CONF'
# Load after the launcher and any local status-format overrides.
if-shell -F '#{==:#{status},5}' {
    set -gF 'status-format[3]' '#[align=left,fg=colour82]##(python3 ~/.local/bin/tmux-subscription-usage.py)  ##(#{@launchbar-muse-usage})'
} {
    set -gF 'status-format[2]' '#[align=left,fg=colour82]##(python3 ~/.local/bin/tmux-subscription-usage.py)  ##(#{@launchbar-muse-usage})'
}
CONF
config="$HOME/.tmux.conf"
include='source-file ~/.config/tmux/launchbar-usage.conf'
if ! grep -qxF "$include" "$config" 2>/dev/null; then
    if [ -f "$config" ]; then
        cp "$config" "$config.backup-$(date +%Y%m%d-%H%M%S)"
    fi
    printf '\n%s\n' "$include" >> "$config"
fi
if tmux list-sessions >/dev/null 2>&1; then
    tmux source-file "$config"
    tmux refresh-client -S
fi
echo 'Usage row installed: Claude / Codex / agy / Muse. Refresh interval: 5 minutes.'
