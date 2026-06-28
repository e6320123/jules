import pytest
from playwright.sync_api import Page, expect
import os

# Helper to clear localStorage before each test
@pytest.fixture(autouse=True)
def clear_storage(page: Page):
    page.goto("/")
    page.evaluate("localStorage.clear()")
    page.reload()

def test_dashboard_initial_state(page: Page):
    page.goto("/")
    expect(page.locator("text=HR 管理系統")).to_be_visible()
    expect(page.locator("text=職缺管理面板")).to_be_visible()
    # By default, there should be 3 jobs from DEFAULT_JOBS
    expect(page.locator("#job-count")).to_have_text("3")

def test_add_job(page: Page):
    page.goto("/")
    page.click("#add-job-btn")

    expect(page.locator("#modal-title")).to_have_text("新增職缺")

    page.fill("#job-title", "測試工程師")
    page.fill("#job-dept", "QA部")
    page.fill("#job-loc", "台中市")
    page.select_option("#job-type", "約聘")
    page.select_option("#job-status", "徵才中")

    page.click("#save-job")

    # Check if job is added
    expect(page.locator("text=測試工程師")).to_be_visible()
    expect(page.locator("text=QA部 · 台中市 · 約聘")).to_be_visible()
    expect(page.locator("#job-count")).to_have_text("4")

def test_search_job(page: Page):
    page.goto("/")
    # Initial count is 3
    expect(page.locator("#job-count")).to_have_text("3")

    # Search for '資深' (matches '資深軟體工程師')
    page.fill("#search-input", "資深")
    expect(page.locator("#job-count")).to_have_text("1")
    expect(page.locator("text=資深軟體工程師")).to_be_visible()
    expect(page.locator("text=產品經理")).not_to_be_visible()

    # Clear search
    page.fill("#search-input", "")
    expect(page.locator("#job-count")).to_have_text("3")

def test_edit_job(page: Page):
    page.goto("/")
    # Click edit for the first job (資深軟體工程師)
    first_job_edit = page.locator(".edit-btn").first
    first_job_edit.click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")
    expect(page.locator("#job-title")).to_have_value("資深軟體工程師 (Backend)")

    # Update title
    page.fill("#job-title", "資深後端工程師")
    page.select_option("#job-status", "已結束")
    page.click("#save-job")

    # Verify update
    expect(page.locator("text=資深後端工程師")).to_be_visible()
    # Scoping the search to #job-list to avoid strict mode violation with the option in the hidden modal
    expect(page.locator("#job-list").get_by_text("已結束")).to_be_visible()
    expect(page.locator("text=資深軟體工程師 (Backend)")).not_to_be_visible()

def test_delete_job(page: Page):
    page.goto("/")
    expect(page.locator("#job-count")).to_have_text("3")

    # Click delete for the first job and handle confirm dialog
    page.on("dialog", lambda dialog: dialog.accept())
    page.locator(".delete-btn").first.click()

    expect(page.locator("#job-count")).to_have_text("2")
    expect(page.locator("text=資深軟體工程師 (Backend)")).not_to_be_visible()
