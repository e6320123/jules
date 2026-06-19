import pytest
import re
from playwright.sync_api import Page, expect

@pytest.fixture(scope="function", autouse=True)
def setup_storage(page: Page):
    # Clear localStorage to ensure a clean state
    page.goto("/")
    page.evaluate("localStorage.clear()")
    page.reload()

def test_add_job(page: Page):
    page.goto("/")
    page.click("#add-job-btn")

    page.fill("#job-title", "測試工程師")
    page.fill("#job-dept", "測試部")
    page.fill("#job-loc", "台中市")
    page.select_option("#job-type", "全職")
    page.select_option("#job-status", "徵才中")

    page.click("#save-job")

    expect(page.locator("#job-list")).to_contain_text("測試工程師")
    expect(page.locator("#job-list")).to_contain_text("測試部")
    expect(page.locator("#job-list")).to_contain_text("台中市")

def test_search_job(page: Page):
    page.goto("/")
    # Initial jobs exist
    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師 (Backend)")

    page.fill("#search-input", "UI/UX")
    expect(page.locator("#job-list")).to_contain_text("UI/UX 設計師")
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師 (Backend)")

    page.fill("#search-input", "")
    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師 (Backend)")

def test_edit_job(page: Page):
    page.goto("/")
    # Click edit for the first job
    page.locator(".edit-btn").first.click()

    # Check if modal is populated
    expect(page.locator("#modal-title")).to_have_text("編輯職缺")

    page.fill("#job-title", "更新後的職稱")
    page.select_option("#job-status", "已結束")
    page.click("#save-job")

    expect(page.locator("#job-list")).to_contain_text("更新後的職稱")
    expect(page.locator("#job-list")).to_contain_text("已結束")

def test_delete_job(page: Page):
    page.goto("/")
    # Listen for confirm dialog
    page.on("dialog", lambda dialog: dialog.accept())

    initial_count = page.locator(".delete-btn").count()
    page.locator(".delete-btn").first.click()

    # Wait for deletion
    page.wait_for_timeout(500)
    expect(page.locator(".delete-btn")).to_have_count(initial_count - 1)
