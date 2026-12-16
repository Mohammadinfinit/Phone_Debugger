# Phone Debugger

A Windows desktop utility for controlling an Android device over **Android Debug Bridge (ADB)**. It provides a live screen preview and lets you interact with the phone using your computer's mouse and keyboard.

> **Project status:** Initial public-ready packaging of the supplied application. The software has not been independently tested against every Android device or Windows configuration.

## Features

- Detects an ADB-connected Android device and displays its manufacturer, model, and Android version.
- Shows a live phone-screen preview (the current capture loop targets approximately 5 frames per second).
- Sends touch taps by clicking the preview.
- Sends swipe gestures by dragging on the preview or using the directional controls.
- Provides Home, Back, Recent Apps, screen power, and volume controls.
- Captures screenshots and saves them in the application's working directory.
- Launches common apps (Instagram, YouTube, WhatsApp, and Chrome) and apps by package name.
- Sends text to the focused Android input field.

## Requirements

- Windows 10 or Windows 11 (the included ADB executables are Windows binaries).
- Python 3.9 or newer.
- Tkinter (normally included with the standard Windows Python installer).
- Pillow.

## Quick start

1. Install Python 3.9+ from [python.org](https://www.python.org/downloads/). During setup, enable **Add Python to PATH**.
2. Extract the project folder. Keep `adb_files` beside `phone_debugger.py`.
3. Open a terminal in the project folder.
4. Install the Python dependency:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. On the Android phone, enable **Developer options** and **USB debugging**.
6. Connect the phone with a USB data cable. Unlock the phone and accept the RSA debugging authorization prompt.
7. Run:

   ```bash
   python phone_debugger.py
   ```

8. If the device is not detected, press the refresh button in the Status panel.

## Connecting a phone

- Use a data-capable USB cable.
- Enable USB debugging in Android Developer options.
- Accept the computer's RSA authorization prompt on the phone.
- Run `adb devices` in a terminal to verify that the device appears with the state `device`.
- If it appears as `unauthorized`, unlock the phone and accept the prompt. If it does not appear, check the USB mode, cable, Windows device driver, and ADB installation.

## Controls

| Control | Action |
|---|---|
| Phone preview click | Tap the corresponding point on the phone |
| Phone preview drag | Swipe across the phone screen |
| Directional arrows | Send horizontal or vertical swipe gestures |
| Home / Back / Recent | Send the corresponding Android navigation key |
| Lock / Unlock | Send the Android power key event |
| Volume up / down | Change device volume |
| Screenshot | Save a PNG screenshot in the current working directory |
| App shortcuts | Attempt to launch the configured package |
| Custom package | Launch an app by its Android package name |
| Text | Type text into the currently focused Android field |
| Start Stream | Start or stop the screen preview |

## Project layout

```text
Phone-Debugger/
├── adb_files/
│   ├── adb.exe
│   ├── AdbWinApi.dll
│   └── AdbWinUsbApi.dll
├── .github/
│   └── ISSUE_TEMPLATE/
│       ├── bug_report.md
│       └── feature_request.md
├── phone_debugger.py
├── requirements.txt
├── .gitignore
├── CHANGELOG.md
├── CONTRIBUTING.md
├── SECURITY.md
└── README.md
```

## Notes and limitations

- The included ADB binaries are for Windows. On other operating systems, install the matching official Android SDK Platform-Tools and ensure `adb` is available on `PATH`; this project has not been packaged or tested for those platforms.
- The application currently selects the first connected, authorized device reported by ADB.
- The preview is based on repeated screenshots, not a low-latency video transport. Actual frame rate depends on the phone, USB connection, and computer.
- Some Android devices, protected apps, secure screens, or OEM policies may restrict screenshots or input simulation.
- The Lock and Unlock controls both send the Android power key event; the resulting state depends on the phone's current screen state.
- Text entry uses ADB's `input text` command. Special characters may not be handled identically by every Android keyboard.
- The app logs the text sent through its Text field. Avoid typing passwords or other secrets through that field.
- This tool controls a device only after the user enables and authorizes ADB debugging. Use it only with devices you own or are authorized to administer.

## Dependencies

Python dependency: [Pillow](https://pypi.org/project/Pillow/). Tkinter is part of the Python standard library on typical Windows installations.

## License

No open-source license has been selected for this repository yet. Unless the project owner adds a license, normal copyright restrictions apply and reuse is not automatically permitted.

## Acknowledgements

- Android Debug Bridge (ADB), part of Android SDK Platform-Tools.
- Pillow for image decoding and resizing.
