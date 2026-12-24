"""Starts the browser that is installed on this machine."""
import glob, os


def chromium(play):
    found = sorted(glob.glob(os.path.expanduser('~/.cache/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell')))
    return play.chromium.launch(executable_path=found[-1] if found else None)
