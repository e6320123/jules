from playwright.sync_api import sync_playwright

def capture():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto("http://localhost:3000")
        page.screenshot(path="verification/dashboard_final.png")
        browser.close()

if __name__ == "__main__":
    capture()
