import sys
import subprocess
import os

def check_python():
    print("Checking Python version...", end=" ")
    version = sys.version_info
    if version.major == 3 and version.minor >= 8:
        print(f"OK ({sys.version.split()[0]})")
        return True
    else:
        print(f"FAIL (Requires Python 3.8+, Found {sys.version.split()[0]})")
        return False

def check_playwright():
    print("Checking Playwright installation...", end=" ")
    try:
        from playwright.sync_api import sync_playwright
        print("OK (Module found)")
        return True
    except ImportError:
        print("FAIL (Module not found. Run 'pip install playwright')")
        return False

def check_browser_launch():
    print("Checking Browser Launch (Chromium, Headless)...", end=" ")
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto("https://www.google.com")
            title = page.title()
            browser.close()
            print(f"OK (Launched successfully, Title: '{title}')")
            return True
    except Exception as e:
        print(f"FAIL (Error launching browser: {e})")
        return False

def main():
    print("=== VoidScanner Environment Check ===")
    checks = [
        check_python(),
        check_playwright(),
        check_browser_launch()
    ]
    
    if all(checks):
        print("\n[SUCCESS] Environment is ready for VoidScanner.")
    else:
        print("\n[FAILURE] Please fix the issues above before proceeding.")

if __name__ == "__main__":
    main()
