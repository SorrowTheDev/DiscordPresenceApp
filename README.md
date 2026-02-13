# Discord Presence App

A clean, dark-themed **Discord Rich Presence** application with tray support, persistent input saving, and a minimal sharp-corner UI inspired by NextUI.

This app allows you to set a custom Discord Rich Presence easily without any console commands. It can run in the background minimized to the system tray, and your settings are saved between sessions.

---

## Features

* Sharp-corner, dark UI with blue accent buttons
* Minimize to system tray with working tray icon
* Animated footer with “Made with love by feelsorrow”
* Persistent input data (`Client ID`, `Details`, `State`, `Hover Text`)
* Start/Stop Discord Rich Presence at any time
* Works as Python script or standalone EXE

---

## Example

Here’s what the app looks like:

![Discord Presence App Example](https://i.imgur.com/ttgZQks.png)

---

## Installation

1. Clone this repository:

```
git clone https://github.com/SorrowTheDev/DiscordPresenceApp.git
cd DiscordPresenceApp
```

2. Install dependencies:

```
pip install -r requirements.txt
```

> Dependencies include:
>
> * `customtkinter`
> * `pypresence`
> * `pystray`
> * `Pillow`

3. Run the app:

```
python discord_presence_app.py
```

---

## Compiling to EXE

To make a standalone executable:

```
pyinstaller --onefile --noconsole --icon=icon.ico --add-data "icon.ico;." discord_presence_app.py
```

After compilation, your EXE will be in the `dist/` folder.

---

## Usage

1. Open the app.
2. Enter your Discord **Client ID**.
3. Fill in the **Details**, **State**, and **Hover Text** fields.
4. Click **Start Presence** to activate Rich Presence.
5. Click **Stop Presence** to disable.
6. Use **Minimize to Tray** to keep the app running in the background.
7. Close the app or reopen it; your previous input will be restored automatically.

---

## Notes

* Ensure `icon.ico` is present in the same folder as the script or EXE.
* The app works on **Windows**.
* Your input data is stored in `presence_data.json` next to the EXE/script.

---

## License

This project is licensed under the MIT License.

---

Made with ❤️ by **feelsorrow**