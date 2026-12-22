# Breeze Theme Editor

**Version 0.3.1** · [NanoVNA-H4 Breeze](https://github.com/ozzysv/NanoVNA-H4-Breeze) · Firmware 0.9.0-0066

Create and edit colour themes for your NanoVNA-H4 on a computer. Preview changes across menus, graphs and calibration screens before copying `themes.ini` to the instrument.

[Windows setup](#windows) · [Linux setup](#linux) · [Create a theme](#create-a-theme) · [Install on the H4](#install-on-the-h4)

## Preview

![Breeze Theme Editor on Windows showing the Phosphor palette on the NanoVNA-H4 Measurements screen](doc/breeze-theme-editor.webp)

*The editor is previewing Phosphor while Breeze remains the active theme. You can try different colours without changing the startup theme.*

## What you need

- A Windows or Linux computer with a graphical desktop.
- **Python 3.9 or later** with **Tkinter** (Tcl/Tk).
- The complete extracted editor folder. Keep `screens.h4`, `translations.tsv`, `themes.ini` and the Python files together.

The editor runs offline. It needs no third-party Python packages, additional fonts or connected NanoVNA. You only need access to the microSD card when transferring themes.

### Windows

1. Download [Python for Windows](https://www.python.org/downloads/windows/) if needed. During installation, include Tcl/Tk and IDLE. Enable **Add Python to PATH** if offered.
2. Extract the entire Breeze Theme Editor ZIP to a writable folder.
3. Open the extracted folder and double-click **Start.bat**.

If the editor does not start, open PowerShell in the extracted folder and run these commands one at a time.

```powershell
py -3 --version
py -3 -m tkinter
py -3 breeze_theme_editor.py themes.ini
```

The second command opens a small Tk test window. Close it before running the editor. If Windows cannot find `py`, replace `py -3` with `python` in all three commands. If Tkinter is missing, modify the Python installation to include Tcl/Tk.

### Linux

On Ubuntu or Debian, install Python and Tkinter.

```bash
sudo apt update
sudo apt install python3 python3-tk
```

Open a terminal in the extracted editor folder and run the following commands. Close the Tk test window before starting the editor.

```bash
python3 --version
python3 -m tkinter
python3 breeze_theme_editor.py themes.ini
```

If Tk reports that no display is available, start the editor from a graphical desktop session.

## Create a theme

1. **Back up your existing file.** If the H4 already has custom themes, copy `/Settings/themes.ini` to your computer and use **Open...** to edit the copy.
2. Select a starting palette under **Editing theme**. The editor includes Breeze, Night, Day, Phosphor and Amber.
3. Choose **Duplicate** and give the copy a unique name, such as `Field Day`.
4. Pick an **H4 screen**. Double-click a colour in the preview to open the picker, or right-click to see which settings affect that pixel.
5. For a precise colour, enter a value such as `#33FF66` and press **Enter**. Use **Show example** to find a screen that uses the selected setting.
6. Check contrast on graphs, highlighted buttons, calibration steps and low-battery indicators. Enable **RGB565** to approximate the H4 display.

The editor includes **28 screen layouts, 55 preview states and 42 adjustable parameters**. The previews use sample data from the Breeze simulator. The physical display may reproduce colours and transparency slightly differently.

## Install on the H4

1. Select the theme you want at startup and click **Set active on SD**. This changes the active theme in the open document.
2. Click **Save as...** and save the file as `themes.ini` on your computer.
3. Use a card reader or select **Mass Storage** on the H4 USB screen. Copy the file to the card at `/Settings/themes.ini`.
4. Safely eject the drive, restart the H4 and check **Settings → Theme**.

> **Important:** Replacing the file replaces the entire theme collection. Keep the original file so you can restore it later. Saving also rewrites the INI formatting and removes comments.

## Compatibility

| Item | Supported values |
|---|---|
| File format | Breeze themes v1 |
| Colours | 41 values in `#RRGGBB` format |
| Graph overlay | `overlay_opacity` from 0 to 100% |
| Theme name | 1–23 ASCII characters. Start with a letter or digit. Spaces, hyphens and underscores are allowed after the first character. |
| Reserved names | `settings`, `DEFAULT` |
| File size | Up to 64 KiB |
| Interface languages | Ukrainian, English, German, Portuguese (Portugal), Spanish, French and Italian |

The editor remembers the interface language separately from the H4 theme file.

## License

Breeze Theme Editor is licensed under the [GNU General Public License, version 3](LICENSE) (GPL-3.0-only).
