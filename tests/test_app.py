from playwright.sync_api import sync_playwright, expect
import subprocess
import time
import os

# Start the server for testing on port 3002
process = subprocess.Popen(["python3", "-m", "http.server", "3002"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1) # Wait for server to start

def test_full_workflow():
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto("http://localhost:3002")

            print("1. Checking Initial State...")
            expect(page.locator("#job-count")).to_have_text("3")

            print("2. Testing Add Job...")
            page.get_by_role("button", name="+ 新增職缺").click()
            page.locator("#job-title").fill("Automated Test Job")
            page.locator("#job-dept").fill("QA")
            page.locator("#job-loc").fill("Remote")
            page.locator("#job-type").select_option("兼職")
            page.get_by_role("button", name="儲存").click()

            expect(page.locator("#job-count")).to_have_text("4")
            expect(page.get_by_text("Automated Test Job")).to_be_visible()

            print("3. Testing Edit Job...")
            # Find the newly added job's edit button (it should be the first one since we used unshift)
            page.locator(".edit-btn").first.click()
            expect(page.locator("#modal-title")).to_have_text("編輯職缺")
            page.locator("#job-title").fill("Automated Test Job - Updated")
            page.locator("#job-status").select_option("已結束")
            page.get_by_role("button", name="儲存").click()

            expect(page.get_by_text("Automated Test Job - Updated")).to_be_visible()
            expect(page.locator("#job-list").get_by_text("已結束")).to_have_count(1)

            print("4. Testing Delete Job...")
            # Handle confirmation dialog
            page.once("dialog", lambda dialog: dialog.accept())
            page.locator(".delete-btn").first.click()

            expect(page.locator("#job-count")).to_have_text("3")
            expect(page.get_by_text("Automated Test Job - Updated")).not_to_be_visible()

            browser.close()
            print("All tests passed!")
    except Exception as e:
        print(f"Test failed: {e}")
        exit(1)
    finally:
        process.terminate()

if __name__ == "__main__":
    test_full_workflow()
