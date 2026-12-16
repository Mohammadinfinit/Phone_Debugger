# Contributing

Thanks for your interest in improving Phone Debugger.

## Before opening an issue

- Check whether the issue already exists.
- Include your Windows version, Python version, Android version, and device model where relevant.
- Include the exact error message and steps to reproduce it.
- Do not attach screenshots containing private notifications, messages, account details, or other personal information.

## Development setup

```bash
python -m venv .venv
.venv\\Scripts\\activate
python -m pip install -r requirements.txt
python phone_debugger.py
```

Tkinter is supplied by the Python installation on standard Windows builds.

## Pull requests

- Keep changes focused and explain the user-visible impact.
- Test with an authorized Android device when possible.
- Do not commit credentials, private device data, screenshots, logs, or personal information.
- Document new dependencies and update the README when setup or behavior changes.
