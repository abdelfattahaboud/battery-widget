# 🔋 Battery Widget

<p align="center">
  <img src="screenshot.png" alt="Battery Widget showing connected Bluetooth devices and their battery levels" width="420">
</p>

<p align="center">
  <strong>A tiny floating widget that shows the battery level of your Bluetooth devices — always visible, never in the way.</strong><br>
  Keyboards, mice, earbuds, headsets: if it's connected over Bluetooth, this little card keeps an eye on its battery for you.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/Platform-Windows-0078D6?logo=windows&logoColor=white" alt="Windows">
  <img src="https://img.shields.io/badge/Dependencies-none-brightgreen" alt="No dependencies">
  <img src="https://img.shields.io/badge/License-MIT-green" alt="MIT License">
</p>

---

## ✨ Features

- **Live Bluetooth battery levels** — percentage and a drawn battery icon for every connected Bluetooth device that reports one (keyboards, mice, earbuds, headsets…)
- **Floating, always-on-top card** — a borderless, transparent window that stays on top of everything and can be **dragged anywhere** on the screen
- **Auto-refresh every minute** — plus a manual refresh button (⟳) and an "آخر تحديث" (last updated) timestamp in the corner
- **Color-coded battery health**
  - 🟢 Green — 50% and above
  - 🟠 Amber — 20% – 49%
  - 🔴 Red — under 20%, with a "شحن منخفض" (low battery) warning
- **Automatic device icons** — ⌨ for keyboards, 🖱 for mice, 🎧 for audio gear
- **Zero dependencies** — built only with Python's standard library (Tkinter), so it just runs
- **Never freezes the UI** — device queries run on a background thread while the widget stays responsive

## 🚀 Quick Start

### Option A — Run from source

**Requirements:** Python 3.10 or newer on Windows. That's it — no packages to install.

```bash
git clone https://github.com/abdelfattahaboud/battery-widget.git
cd battery-widget

python battery_widget.py
```

> **Tip:** Prefer a ready-made app? Grab `BatteryWidget.exe` from the [Releases](https://github.com/abdelfattahaboud/battery-widget/releases) section — double-click and go, no Python needed.

### Option B — Build your own `.exe`

Double-click **`build_exe.bat`**, or run the same command manually:

```bash
pip install pyinstaller
python -m PyInstaller --onefile --noconsole --icon battery.ico --name BatteryWidget battery_widget.py
```

The executable will be created in the `dist\` folder.

## 🎛️ How to Use

- **Move it** — drag the card anywhere on your desktop; it stays on top of other windows
- **Refresh now** — click the ⟳ button in the top-right corner (it also refreshes automatically every 60 seconds)
- **Close it** — click the ✕ button; the widget exits completely
- The card grows and shrinks automatically depending on how many devices are connected, and shows "مفيش أجهزة متوصلة" (no devices connected) when nothing is paired/connected

## ⚙️ How It Works

Windows doesn't offer a simple public API for Bluetooth battery levels, so the widget asks Windows directly with a built-in PowerShell query:

1. `Get-PnpDevice` lists the currently present Bluetooth devices (`BTH*` / `BTHLE*`).
2. For each device it reads the **battery level property** and the **connected-state property** from the PnP device store.
3. Results are parsed in Python — including the classic duplicate `"… Hands-Free AG"` audio entries, which are merged, and BLE devices (like many keyboards) whose battery reading itself proves they're connected.
4. The query runs on a background thread (it can take a few seconds), and the UI polls for the result, then redraws the card.

## 🗂️ Project Structure

```
battery-widget/
├── battery_widget.py    # The entire app (UI + device polling)
├── battery.ico          # App icon used for the executable
├── build_exe.bat        # One-click PyInstaller build script
├── screenshot.png       # Screenshot shown above
└── README.md
```

## 🛠️ Tech Stack

| Component | Technology |
| --- | --- |
| Language | Python 3 |
| GUI | Tkinter (built-in) with a custom-drawn `Canvas` interface |
| Device data | PowerShell `Get-PnpDevice` via `subprocess` |
| Background work | `threading` — device queries never block the UI |
| Packaging | PyInstaller |

## 📝 Notes

- **Windows only** — the app relies on Windows' PnP device store and PowerShell, both built into Windows 10 and 11.
- Battery percentages are shown for devices that report them; other connected devices are shown with a green dot instead.
- The first refresh after launching can take a few seconds while Windows is queried — the footer shows "بيحدّث…" (updating) until the first result arrives.
- Device icon guesses are based on keywords in the device name (`icon_for()` in the code) — feel free to add your own brands to the list.

## 📄 License

Released under the [MIT License](LICENSE) — feel free to use, modify, and share.
