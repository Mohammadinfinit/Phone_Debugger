# Phone Debugger v1.0.0

Initial packaged release of Phone Debugger.

## Included
- ADB device detection and device information.
- Live Android screen preview.
- Mouse-based taps and swipes.
- Navigation, power, and volume controls.
- Screenshot capture.
- Common app shortcuts and custom package launching.
- Text input through ADB.
- Bundled Windows ADB executable and supporting DLLs.
- README, dependency file, contribution guide, security policy, and issue templates.

## Requirements
- Windows 10/11
- Python 3.9+
- Pillow (`python -m pip install -r requirements.txt`)
- Android device with USB debugging enabled and this computer authorized

## Run
```bash
python phone_debugger.py
```

See `README.md` for full setup and troubleshooting instructions.

## Known limitations
- The included ADB binaries target Windows.
- The app currently uses the first authorized device returned by ADB.
- Screen preview is screenshot-based and its actual frame rate varies.
- The Lock and Unlock buttons both send the Android power key event.
