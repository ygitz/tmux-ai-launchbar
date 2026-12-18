# tmux-ai-launchbar

Launch Claude Code, Codex, OpenCode, or Muse from your tmux status bar in the current pane's directory.

```text
[Claude] [Codex] [OpenCode] [Muse] [Shell]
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

## License

MIT
