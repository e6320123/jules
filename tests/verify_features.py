import pytest
import re
from playwright.sync_api import Page, expect

@pytest.fixture(autouse=True)
def setup_page(page: Page, base_url: str):
    page.goto(base_url)
    # Clear localStorage to have a clean state if possible,
    # though the app initializes with DEFAULT_JOBS if empty.
    page.evaluate("localStorage.clear()")
    page.reload()

def test_dashboard_initial_state(page: Page):
    expect(page.locator("h1")).to_contain_text("職缺管理面板")
    # DEFAULT_JOBS has 3 items
    expect(page.locator("#job-count")).to_have_text("3")
    expect(page.locator("#job-list li")).to_have_count(3)

def test_add_job(page: Page):
    page.click("#add-job-btn")
    page.fill("#job-title", "New QA Engineer")
    page.fill("#job-dept", "QA Team")
    page.fill("#job-loc", "Taipei")
    page.select_option("#job-type", "全職")
    page.select_option("#job-status", "徵才中")
    page.click("#save-job")

    expect(page.locator("#job-list")).to_contain_text("New QA Engineer")
    expect(page.locator("#job-count")).to_have_text("4")

def test_search_job(page: Page):
    # Initial search for "Backend"
    page.fill("#search-input", "Backend")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師 (Backend)")

    # Search for "產品部"
    page.fill("#search-input", "產品部")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-list")).to_contain_text("產品經理 (Mobile)")

    # Clear search
    page.fill("#search-input", "")
    expect(page.locator("#job-list li")).to_have_count(3)

def test_edit_job(page: Page):
    # Edit the first job (資深軟體工程師)
    # Using locator to find the specific item's edit button
    job_item = page.locator("#job-list li").filter(has_text="資深軟體工程師 (Backend)")
    job_item.locator(".edit-btn").click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")
    page.fill("#job-title", "Updated Backend Engineer")
    page.select_option("#job-status", "已結束")
    page.click("#save-job")

    expect(page.locator("#job-list")).to_contain_text("Updated Backend Engineer")
    # Verify status badge color change (已結束 is bg-red-100)
    status_badge = page.locator("#job-list li").filter(has_text="Updated Backend Engineer").locator("span.rounded-full")
    expect(status_badge).to_have_class(re.compile(r".*bg-red-100.*"))

def test_delete_job(page: Page):
    # Handle confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    initial_count = page.locator("#job-list li").count()

    # Delete "UI/UX 設計師"
    job_item = page.locator("#job-list li").filter(has_text="UI/UX 設計師")
    job_item.locator(".delete-btn").click()

    expect(page.locator("#job-list")).not_to_contain_text("UI/UX 設計師")
    expect(page.locator("#job-list li")).to_have_count(initial_count - 1)
