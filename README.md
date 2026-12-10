# Tinker-Plus

Tinker-Plus is a robust tool tailored for advanced PC gamers seeking greater
control and optimization of their gaming setups on Steam. It offers seamless
integration and powerful features to enhance customization, resolve
compatibility issues, and fine-tune runtime configurations for a smoother gaming
experience.

## Key Features

Tinker-Plus comes with versatile functionality, including:

- **Steam Integration:** Optimize settings and configurations for specific Steam
  games.
- **Proton Customization:** Enable or disable features like WineD3D, DXVK, and
  others for better compatibility, including the Proton 11 and GE-Proton
  specific options.
- **GE-Proton Installer:** Download, verify and install GE-Proton releases from
  the command line or the GUI.
- **Winetricks Support:** Easily manage game-specific requirements with
  Winetricks.
- **Dynamic Folder Linking:** Organize and manage game data efficiently.
- **SDL Configuration:** Adjust video drivers and SDL environment variables for
  improved performance.
- **External Tools:**
  - **GameMode:** Boost performance with system-level tuning.
  - **GameScope:** Enhance your gaming interface for immersive experiences.
- **Steam Utilities:** Utilize wrapper commands, Sniper, and Reaper tools for
  advanced game management. The container runtime a Proton version requires
  (for example Steam Linux Runtime 4.0 for GE-Proton 11) is detected from the
  selected tool.
- **Environment Optimization:** Enhance compatibility by adjusting runtime
  environments dynamically.

## Why Choose Tinker-Plus?

For gamers and power users who demand full control over their gaming
environment, Tinker-Plus simplifies complex configuration tasks. It empowers
users to fine-tune and micromanage their setups with ease, ensuring an optimized
experience for Steam gaming.

## Installation

Requirements: Python 3.13+ and [uv](https://docs.astral.sh/uv/). The GUI needs
Tk (for example the `tk` package on Arch or `python3-tk` on Debian/Ubuntu).
uv is set to prefer the system Python, because uv's standalone Pythons ship a Tk
without Xft and the GUI would fall back to a pixelated bitmap font.

1. Clone the repository or download the binaries.
2. From the repository folder, install the dependencies and run the installer:

```bash
uv sync
uv run main.py install
```

The installer generates the `tinker-plus.sh` launcher for this checkout,
links it as `~/.local/bin/tplus`, and registers Tinker-Plus as a Steam
compatibility tool in `~/.local/share/Steam/compatibilitytools.d/Tinker-Plus`.
Restart Steam afterwards so it picks up the new tool.

Once installed, the `tplus` command is available globally for your user.

> [!NOTE]
> The launcher points to the folder where you ran the installer. If you move
> the repository, or the generated `tinker-plus.sh` gets deleted (for example
> by `git clean`), run `uv run main.py install` again.

## Usage

Tinker-Plus integrates seamlessly with Steam as a Command Modifier or
Compatibility Tool.

## Configuration properties

[See the reference](./configuration_reference.md)

### Running with Modifications

To apply game-specific settings, use the following command for each game:

```bash
tplus run %command%
```

Options that follow the game executable, such as `-uplay_steam_mode`, are
passed through to the game untouched.

### Proton and GE-Proton options

The **Proton** tab covers the common `PROTON_*` switches, the options added in
Proton 11 (such as `PROTON_NO_NTSYNC`, which replaces the obsolete
`PROTON_NO_ESYNC`), and the GE-Proton specific ones (`PROTON_NO_D3D12`,
`PROTON_FSR4_UPGRADE`, `PROTON_FORCE_HDR`, ...). Settings that Proton reads from
`STEAM_COMPAT_CONFIG` (`PROTON_VKD3D_FL12`, `PROTON_CMDLINE_APPEND`, ...) are
merged into the value Steam already sets.

When you enable an option the selected Proton version does not support,
Tinker-Plus logs a warning. The option is still applied. The check is skipped
when the version cannot be determined. See the
[configuration reference](./configuration_reference.md) for every property.

### Managing GE-Proton

Tinker-Plus can download GE-Proton releases from GitHub, verify their SHA-512
checksum and install them into Steam's `compatibilitytools.d` folder:

```bash
tplus ge-proton list                      # latest releases, * marks installed ones
tplus ge-proton install                   # install the latest release
tplus ge-proton install GE-Proton11-17    # install a specific release
tplus ge-proton remove GE-Proton11-17     # remove an installed release
```

Use `--dry` to preview a change without applying it, and `--dir PATH` to use a
different install folder. Only the latest 15 releases are listed, and old
versions are never removed automatically.

The same is available in the configuration window under **Actions → Manage
GE-Proton**. Installed versions show up right away in the **Proton Version to
use** dropdown.

### Configuration window

The window opens before the game starts and counts down to an automatic launch
(`GUI_AUTORUN_TIMEOUT`, set to 0 to disable). Any click or key press stops the
countdown. Each feature has its own tab, which scrolls when the content does not
fit, and the window uses your GNOME or KDE interface font.

### Feature Customization

Tinker-Plus offers flexible configurations to match your gaming requirements:

- Fine-tune Proton settings for particular games.
- Link user or public folders dynamically for better data management.
- Use Winetricks for tailored game setup adjustments.
- Leverage GameScope or GameMode for enhanced system performance and graphics.

## Contributing

We welcome contributions! Fork the repository and submit your issues or pull
requests to help improve Tinker-Plus.

## License

Tinker-Plus is distributed under the MIT License.
