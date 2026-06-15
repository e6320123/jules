import pytest
from playwright.sync_api import Page, expect
import time

@pytest.fixture(autouse=True)
def setup(page: Page):
    # Clear localStorage before each test
    page.goto("/")
    page.evaluate("localStorage.clear()")
    page.reload()

def test_dashboard_initial_state(page: Page):
    expect(page.locator("h1")).to_contain_text("職缺管理面板")
    # DEFAULT_JOBS should be visible (3 items)
    expect(page.locator("#job-list li")).to_have_count(3)
    expect(page.locator("#job-count")).to_have_text("3")

def test_add_job(page: Page):
    page.click("#add-job-btn")
    expect(page.locator("#job-modal")).to_be_visible()
    expect(page.locator("#modal-title")).to_have_text("新增職缺")

    page.fill("#job-title", "測試工程師")
    page.fill("#job-dept", "QA部")
    page.fill("#job-loc", "遠端")
    page.select_option("#job-type", "約聘")
    page.select_option("#job-status", "徵才中")

    page.click("#save-job")

    # Modal should be hidden
    expect(page.locator("#job-modal")).to_be_hidden()

    # New job should be in the list
    expect(page.locator("#job-list")).to_contain_text("測試工程師")
    expect(page.locator("#job-list")).to_contain_text("QA部")
    expect(page.locator("#job-count")).to_have_text("4")

def test_edit_job(page: Page):
    # Edit the first job (資深軟體工程師 (Backend))
    first_job_row = page.locator("#job-list li").first
    first_job_row.locator(".edit-btn").click()

    expect(page.locator("#job-modal")).to_be_visible()
    expect(page.locator("#modal-title")).to_have_text("編輯職缺")

    page.fill("#job-title", "更新後的工程師")
    page.click("#save-job")

    expect(page.locator("#job-modal")).to_be_hidden()
    expect(page.locator("#job-list")).to_contain_text("更新後的工程師")
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師 (Backend)")

def test_delete_job(page: Page):
    # Delete the second job (產品經理 (Mobile))
    page.on("dialog", lambda dialog: dialog.accept()) # Handle confirm dialog

    job_to_delete = page.locator("#job-list li", has_text="產品經理 (Mobile)")
    job_to_delete.locator(".delete-btn").click()

    expect(page.locator("#job-list")).not_to_contain_text("產品經理 (Mobile)")
    expect(page.locator("#job-count")).to_have_text("2")

def test_search_job(page: Page):
    # Search for '設計部'
    page.fill("#search-input", "設計部")

    # Only 1 job should remain
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-list")).to_contain_text("UI/UX 設計師")
    expect(page.locator("#job-count")).to_have_text("1")

    # Search for non-existent
    page.fill("#search-input", "不存在的部門")
    expect(page.locator("#job-list li")).to_have_count(0)
    expect(page.locator("#job-count")).to_have_text("0")

    # Clear search
    page.fill("#search-input", "")
    expect(page.locator("#job-list li")).to_have_count(3)
