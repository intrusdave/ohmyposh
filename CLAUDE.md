# CLAUDE.md — AI Assistant Guide for intrusdave/ohmyposh

## Repository Overview

This is a personal **Oh My Posh** shell prompt configuration repository. Oh My Posh is a shell-agnostic prompt styling engine that reads a JSON theme file and renders a richly styled terminal prompt.

The repository contains:

| File | Purpose |
|------|---------|
| `config.json` | The Oh My Posh theme/prompt configuration |
| `LICENSE` | GNU General Public License v3 |

There is no build system, no package manager, no CI/CD pipeline, and no test suite — this is a pure configuration repository.

---

## config.json Structure

The configuration follows the [Oh My Posh v2 schema](https://raw.githubusercontent.com/JanDeDobbeleer/oh-my-posh/main/themes/schema.json).

### Top-level keys

```json
{
  "$schema": "...",   // JSON schema reference for editor validation
  "version": 2,       // Oh My Posh config format version
  "final_space": true,// Adds a trailing space after the prompt
  "blocks": [...]     // Array of prompt blocks
}
```

### Block layout

The config defines **3 prompt blocks**:

#### Block 1 — Left-aligned prompt line

Segments (left to right):

| Segment type | Description | Colors |
|---|---|---|
| `root` | Red lightning bolt (⚡) when running as root | bg `#000000`, fg `#dd1e1e` |
| `os` | OS/distro icon (Nerd Font glyph); shows "WSL at" prefix when in WSL | bg `#000000`, fg `#ffffff` |
| `path` | Current working directory path, `agnoster_short` style with folder/separator icons | bg `#272727`, fg `#43CCEA` |
| `git` | Branch name, staged changes (📋), working-tree changes (✏️), stash count (🗃️) | bg `#272727`, fg `#00ff0d` |
| `executiontime` | Last command duration (shown always, "dallas" style, `diamond` shape) | bg `#272727`, fg `#ffffff` |

#### Block 2 — Right-aligned prompt line

| Segment type | Description |
|---|---|
| `session` | SSH icon (when applicable) + `username / hostname` |
| `time` | Current time formatted as `3:04:05 PM` |

#### Block 3 — New line (second prompt line)

| Segment type | Description |
|---|---|
| `status` | Pac-Man icon (🟡) green on success, red when last exit code > 0 |

---

## Nerd Font Icons Used

The configuration uses Unicode code points for Nerd Fonts glyphs. A Nerd Font-patched terminal font is **required** for correct rendering. Key glyphs:

| Usage | Codepoint |
|---|---|
| Lightning bolt (root) | U+26A1 ⚡ |
| Folder separator | U+E0BD |
| Folder icon | U+E5FE |
| Home icon | U+EB06 |
| Git staged | U+F046 |
| Git working | U+F044 |
| Git stash | U+EB4B |
| SSH icon | U+EBA9 |
| Clock icon | U+E31E, U+F0FB |
| Prompt icon (status) | U+F432 (Pac-Man) |
| OS icons | various (U+F300–U+F31C range, U+E711, U+E712, U+E62A) |
| Diamond separators | U+E0B0, U+E0B1, U+E0C5 |

---

## Making Changes

### Editing the theme

1. Edit `config.json` directly — it is the sole artifact of this repository.
2. Validate against the schema (editors with JSON schema support will highlight errors automatically).
3. Test by reloading the shell or running:
   ```sh
   oh-my-posh init <shell> --config ./config.json | source
   # e.g. for bash:
   eval "$(oh-my-posh init bash --config ./config.json)"
   ```

### Common modification patterns

- **Add a segment**: Insert a new object into the appropriate `segments` array with `type`, `style`, `template`, `background`, and `foreground` keys.
- **Change colors**: Update `background` / `foreground` hex values. Use `"transparent"` for no fill.
- **Change icons**: Replace Unicode codepoints — refer to [Nerd Fonts cheat sheet](https://www.nerdfonts.com/cheat-sheet).
- **Change time format**: Modify `"time_format"` in the `time` segment's `properties`. Uses Go time format (`3:04:05 PM` = `h:mm:ss AM/PM`).
- **Show/hide execution time**: The `threshold` property (currently `0`) sets the minimum milliseconds before the segment appears.

### Schema validation

The config declares:
```json
"$schema": "https://raw.githubusercontent.com/JanDeDobbeleer/oh-my-posh/main/themes/schema.json"
```
Use an editor with JSON schema support (VS Code, etc.) to get autocompletion and inline validation.

---

## Oh My Posh Reference

- Official docs: https://ohmyposh.dev/docs
- Segment types reference: https://ohmyposh.dev/docs/segments/overview
- Configuration reference: https://ohmyposh.dev/docs/configuration/overview
- Nerd Fonts: https://www.nerdfonts.com/

---

## Conventions for AI Assistants

- **Do not introduce a build system or test harness** — this is intentionally a config-only repo.
- **Preserve the v2 schema format** — do not upgrade to v3 without explicit instruction.
- **Keep icons as raw Unicode escapes** (e.g. `\uf432`) for portability; do not substitute literal glyph characters in JSON.
- **Validate JSON syntax** before committing — malformed JSON will silently break the prompt.
- **Do not add runtime dependencies** — the only external requirement is the Oh My Posh binary installed separately by the user.
- **Style**: keep `"style": "plain"` on segments unless a diamond/powerline effect is intentionally desired.
