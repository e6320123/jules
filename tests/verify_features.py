import pytest
import re
import os
from playwright.sync_api import Page, expect

# Set base URL for tests
BASE_URL = "http://localhost:3000"

@pytest.fixture(scope="function", autouse=True)
def setup_storage(page: Page):
    # Clear localStorage before each test to ensure a clean state
    page.goto(BASE_URL)
    page.evaluate("localStorage.clear()")
    page.reload()

def test_dashboard_initial_state(page: Page):
    page.goto(BASE_URL)
    expect(page.get_by_text("HR 管理系統")).to_be_visible()
    expect(page.get_by_role("heading", name="職缺管理面板")).to_be_visible()
    # Check for default jobs (defined in index.html)
    expect(page.locator("#job-count")).to_have_text("3")

def test_add_job(page: Page):
    page.goto(BASE_URL)
    page.get_by_role("button", name="+ 新增職缺").click()

    # Fill out the form
    page.get_by_label("職稱", exact=True).fill("QA 工程師")
    page.get_by_label("部門", exact=True).fill("品質保證部")
    page.get_by_label("地點", exact=True).fill("台北市")
    page.get_by_label("職位類型").select_option("全職")
    page.get_by_label("狀態").select_option("徵才中")

    page.get_by_role("button", name="儲存職缺").click()

    # Verify the new job is in the list
    expect(page.get_by_text("QA 工程師")).to_be_visible()
    expect(page.get_by_text("品質保證部")).to_be_visible()
    expect(page.locator("#job-count")).to_have_text("4")

def test_edit_job(page: Page):
    page.goto(BASE_URL)

    # Click edit on the first job (資深軟體工程師)
    first_job = page.locator("#job-list li").first
    first_job.locator(".edit-btn").click()

    # Modify title
    page.get_by_label("職稱", exact=True).fill("資深後端工程師 (Lead)")
    page.get_by_role("button", name="儲存職缺").click()

    # Verify update
    expect(page.get_by_text("資深後端工程師 (Lead)")).to_be_visible()
    expect(page.get_by_text("資深軟體工程師 (Backend)")).not_to_be_visible()

def test_delete_job(page: Page):
    page.goto(BASE_URL)
    initial_count = page.locator("#job-count").inner_text()

    # Handle the confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    # Delete the first job
    page.locator("#job-list li").first.locator(".delete-btn").click()

    # Verify deletion
    expect(page.locator("#job-count")).to_have_text(str(int(initial_count) - 1))

def test_search_job(page: Page):
    page.goto(BASE_URL)

    # Search for "產品"
    search_input = page.get_by_placeholder("搜尋職稱或部門...")
    search_input.fill("產品")

    # Should only show 1 job (產品經理)
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.get_by_text("產品經理 (Mobile)")).to_be_visible()
    expect(page.locator("#job-count")).to_have_text("1")

    # Search for something non-existent
    search_input.fill("不存在的職位")
    expect(page.get_by_text("找不到符合條件的職缺")).to_be_visible()
    expect(page.locator("#job-count")).to_have_text("0")

def test_xss_protection(page: Page):
    page.goto(BASE_URL)
    page.get_by_role("button", name="+ 新增職缺").click()

    xss_payload = "<img src=x onerror=console.log('xss_attempt')>"
    page.get_by_label("職稱", exact=True).fill(xss_payload)
    page.get_by_label("部門", exact=True).fill("Test")
    page.get_by_label("地點", exact=True).fill("Test")

    # Track console messages
    console_messages = []
    page.on("console", lambda msg: console_messages.append(msg.text))

    page.get_by_role("button", name="儲存職缺").click()

    # Verify the payload is rendered as text
    # We use inner_html check because get_by_text might be confused by the tags
    job_list_html = page.locator("#job-list").inner_html()
    assert "&lt;img src=x onerror=console.log('xss_attempt')&gt;" in job_list_html

    # Verify NO console message was triggered by the payload
    assert "xss_attempt" not in console_messages
