import re
import pytest
from playwright.sync_api import Page, expect

@pytest.fixture(autouse=True)
def setup(page: Page, base_url: str):
    page.goto(base_url)
    # Clear localStorage to ensure a clean state
    page.evaluate("localStorage.clear()")
    page.reload()

def test_dashboard_initial_state(page: Page):
    expect(page.locator("h1")).to_contain_text("職缺管理面板")
    # Should have 3 default jobs
    expect(page.locator("#job-list li")).to_have_count(3)
    expect(page.locator("#job-count")).to_have_text("3")

def test_add_job(page: Page):
    page.click("#add-job-btn")
    page.fill("#job-title", "測試工程師")
    page.fill("#job-dept", "QA 部門")
    page.fill("#job-loc", "台中市")
    page.select_option("#job-type", "全職")
    page.select_option("#job-status", "徵才中")
    page.click("#save-job")

    expect(page.locator("#job-list")).to_contain_text("測試工程師")
    expect(page.locator("#job-list")).to_contain_text("QA 部門")
    expect(page.locator("#job-count")).to_have_text("4")

def test_edit_job(page: Page):
    # Edit the first job
    first_job = page.locator("#job-list li").first
    first_job.locator(".edit-btn").click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")
    page.fill("#job-title", "資深後端工程師 (Updated)")
    page.select_option("#job-status", "暫停中")
    page.click("#save-job")

    expect(page.locator("#job-list")).to_contain_text("資深後端工程師 (Updated)")
    expect(page.locator("#job-list")).to_contain_text("暫停中")

def test_delete_job(page: Page):
    # Handle confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    initial_count = page.locator("#job-list li").count()
    page.locator("#job-list li").first.locator(".delete-btn").click()

    expect(page.locator("#job-list li")).to_have_count(initial_count - 1)
    expect(page.locator("#job-count")).to_have_text(str(initial_count - 1))

def test_search_job(page: Page):
    # Search for '產品'
    page.fill("#search-input", "產品")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-list")).to_contain_text("產品部")
    expect(page.locator("#job-count")).to_have_text("1")

    # Search for non-existent
    page.fill("#search-input", "不存在的職位")
    expect(page.locator("#job-list li")).to_have_count(0)
    expect(page.locator("#job-count")).to_have_text("0")

    # Clear search
    page.fill("#search-input", "")
    expect(page.locator("#job-list li")).to_have_count(3)
