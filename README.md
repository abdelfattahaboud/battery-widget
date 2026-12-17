<h1 align="center">🔋 Battery Widget</h1>

<p align="center">
  <b>Your Bluetooth batteries — always on screen, never in the way.</b><br>
  A tiny floating card that watches your keyboards, mice, earbuds and headsets for you.
</p>

<p align="center">
  <a href="https://github.com/abdelfattahaboud/battery-widget/releases"><img src="https://img.shields.io/github/v/release/abdelfattahaboud/battery-widget?color=3b82f6&label=download%20the%20app&logo=windows" alt="Latest release"></a>
  <img src="https://img.shields.io/github/downloads/abdelfattahaboud/battery-widget/total?color=34d399" alt="Total downloads">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/Dependencies-Zero-brightgreen" alt="Zero dependencies">
  <img src="https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011-0078D6?logo=windows&logoColor=white" alt="Windows 10/11">
  <img src="https://img.shields.io/badge/License-MIT-green" alt="MIT License">
</p>

<p align="center">
  <img src="screenshot.png" alt="Battery Widget showing connected Bluetooth devices and their battery levels" width="330">
</p>

<p align="center"><i>Live Bluetooth battery levels in a borderless, always-on-top floating card.</i></p>

---

## 📖 Contents

- [✨ Features](#-features)
- [🚀 Get Started](#-get-started)
- [🎛️ How to Use](#️-how-to-use)
- [⚙️ How It Works](#️-how-it-works)
- [🛠️ Tech Stack](#️-tech-stack)
- [🗂️ Project Structure](#️-project-structure)
- [📝 Good to Know](#-good-to-know)

---

## ✨ Features

| | |
|---|---|
| 🔋 **Live battery levels** | Percentage + a drawn battery icon for every connected Bluetooth device that reports one |
| 🪟 **Floating card** | Borderless, transparent and always on top — **drag it anywhere** on your desktop |
| 🔄 **Hands-free refresh** | Re-checks your devices every 60 seconds, plus a manual ⟳ button and a last-updated timestamp |
| 🟢🟠🔴 **Color-coded health** | Green ≥ 50% · Amber 20–49% · Red < 20% with a low-battery warning |
| 🎧 **Smart device icons** | ⌨ keyboards, 🖱 mice and 🎧 audio gear are recognized automatically |
| ⚡ **Never freezes** | Device queries run on a background thread — the widget stays perfectly responsive |
| 🪶 **Feather-light** | Pure Python standard library. Nothing to install, nothing to maintain |

## 🚀 Get Started

### Option 1 — Just run it (recommended)

1. Download **`BatteryWidget.exe`** from the [**latest release**](https://github.com/abdelfattahaboud/battery-widget/releases)
2. Double-click it — the widget appears on your desktop. No installation, no Python, no dependencies.

> [!NOTE]
> Windows SmartScreen may warn on first launch because the app isn't code-signed. Click **More info → Run anyway**.

### Option 2 — Run from source

**Requirements:** Python 3.10+ on Windows — that's it, zero packages to install.

```bash
git clone https://github.com/abdelfattahaboud/battery-widget.git
cd battery-widget

python battery_widget.py
```

<details>
<summary><b>🔨 Build your own .exe</b></summary>

Double-click **`build_exe.bat`**, or run the same thing by hand:

```bash
pip install pyinstaller
python -m PyInstaller --onefile --noconsole --icon battery.ico --name BatteryWidget battery_widget.py
```

The finished app lands in `dist\BatteryWidget.exe`.

</details>

## 🎛️ How to Use

| Action | How |
|---|---|
| **Move the widget** | Drag it anywhere — it always stays on top |
| **Refresh now** | Click the ⟳ button (top-right) |
| **Close it** | Click the ✕ button — the widget exits completely |
| **Nothing connected?** | It shows *“no devices connected”* and keeps watching in the background |

The card automatically grows and shrinks with the number of connected devices.

## ⚙️ How It Works

Windows has no simple public API for Bluetooth battery levels, so the widget asks Windows directly with a built-in PowerShell query:

```mermaid
flowchart LR
    A[Every 60 seconds] --> B[Background thread]
    B --> C["PowerShell: Get-PnpDevice"]
    C --> D[Read battery + connected state]
    D --> E[Parse & tidy the list]
    E --> F[Redraw the widget]
```

It lists present Bluetooth devices, reads each one's battery-level and connected-state properties from the PnP device store, merges the classic duplicate *“Hands-Free AG”* audio entries, and redraws the card — all without ever blocking the UI.

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Language | 🐍 Python 3 |
| Interface | Tkinter `Canvas`, fully custom-drawn, transparent & borderless |
| Device data | PowerShell `Get-PnpDevice` via `subprocess` |
| Background work | `threading` — slow queries never freeze the window |
| Packaging | PyInstaller → single-file `.exe` |

## 🗂️ Project Structure

```text
battery-widget/
├── battery_widget.py    # The whole app — UI + device polling
├── battery.ico          # App icon used for the executable
├── build_exe.bat        # One-click PyInstaller build script
├── screenshot.png       # Screenshot used in this README
├── BatteryWidget.spec   # PyInstaller build configuration
└── README.md
```

## 📝 Good to Know

- **Windows only** — it relies on the PnP device store and PowerShell, both built into Windows 10 and 11.
- Devices that don't report a battery level are still listed, with a green *connected* dot.
- The first refresh after launch can take a few seconds while Windows is queried — the footer shows an *updating* state until the first result lands.
- Device icons are picked by keywords in the device name — add your own brands in `icon_for()`.

---

<p align="center">
  <b>Made with 🐍 Python & Tkinter — zero dependencies</b><br>
  <sub>Released under the <a href="LICENSE">MIT License</a> — use it, remix it, share it.</sub>
</p>
