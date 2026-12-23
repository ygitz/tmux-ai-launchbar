# tmux-ai-launchbar

Launch Claude Code, Codex, OpenCode, Muse, or agy from your tmux status bar in the current pane's directory.

```text
[Claude] [Codex] [OpenCode] [Muse] [agy] [Shell]
[X] [Detach]
```

The agent and shell buttons open new windows. Click `[X]` to close the current window immediately. Click `[Detach]` to disconnect immediately while keeping the session running. Press your tmux prefix followed by `a` to open the same launcher from the keyboard.

![Codex and Claude opening in separate tmux windows from the same directory](docs/demo.gif)

The demo uses stand-in commands to show which directory each window opens in.

## Install

Requires tmux 3.4 or later. Install the agent CLIs you want to launch and make them available on tmux's `PATH`.

### TPM

Add this line to `~/.tmux.conf` above the TPM initialization line, reload your config, and press prefix + uppercase `I`.

```tmux
set -g @plugin 'ygitz/tmux-ai-launchbar'
```

### Local checkout

Add this line to `~/.tmux.conf`, using the path to your checkout.

```tmux
source-file ~/tmux-ai-launchbar/launchbar.conf
```

Reload with `tmux source-file ~/.tmux.conf`.

## Configuration

The plugin enables mouse support, ensures at least four status lines, places the launcher on the second line, shows Muse usage above the window controls, and puts the controls on the bottom line. It binds prefix + `a` and the left-click handler for the status line. Clicking a regular window tab still selects that window. If your theme or another plugin uses these same settings or bindings, check which configuration loads last.

The Muse row reads up to two allowance percentages from `muse usage` on the machine running tmux. `Muse —` means the command returned no percentages. The row stays blank when `muse` is missing from tmux’s `PATH`.

## Optional subscription usage (Linux / macOS)

Requires Python 3 (`brew install python` on Mac). With a checkout at
`~/.tmux/plugins/tmux-ai-launchbar`, install the usage row with:

```sh
sh ~/.tmux/plugins/tmux-ai-launchbar/scripts/install-usage.sh
```

This adds Claude and Codex used percentages (short window / weekly), agy weekly
used percentages, and Muse allowance percentages. Grok is omitted. agy currently
only supplies a weekly quota, labeled `wk`. Data is cached for five minutes. Muse `データなし` means
no percentage was returned.

Sign in to Claude, Codex, and agy **on each machine**. Claude credentials are read
from macOS Keychain or the local Claude configuration; Codex uses `~/.codex/auth.json`.
The installer copies only program code, never credentials or usage caches.
Ensure `python3`, `agy`, and `muse` are on tmux's PATH; agy also supports
`~/.local/bin/agy`. Homebrew tools may require restarting tmux after installation.

To update on Mac or Linux:

```sh
git -C ~/.tmux/plugins/tmux-ai-launchbar pull --ff-only
sh ~/.tmux/plugins/tmux-ai-launchbar/scripts/install-usage.sh
```

The installer backs up `~/.tmux.conf` before adding its include, preserves existing
settings, and reloads a running tmux server. It supports the launcher's four- and
five-line layouts. Run it after setting up the launcher, and keep the added
`source-file ~/.config/tmux/launchbar-usage.conf` line after local status overrides.

For Herdr, add an entry to your existing `[ui]` section in
`~/.config/herdr/config.toml` after installing the script:

```toml
tab_bar_right = [
  { type = "command", command = "python3 ~/.local/bin/tmux-subscription-usage.py --cached --compact", interval_seconds = 30, timeout_seconds = 5 },
]
```

Run `herdr server reload-config`. `--cached` renders immediately and refreshes
expired data in the background. Concurrent tmux/Herdr requests keep showing the
cached values instead of returning empty output. A first fetch shows `取得中`
in the full display. `--compact` keeps all four providers visible on narrower
Herdr windows; `Muse—` means no usage data. Herdr hides the entire status
area if it cannot fit beside the tabs.

## License

MIT
