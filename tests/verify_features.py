import pytest
import re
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
    expect(page.locator("#job-count")).to_have_text("3")

def test_add_job(page: Page):
    page.get_by_role("button", name="+ 新增職缺").click()
    expect(page.locator("#job-modal")).to_be_visible()

    page.get_by_label("職稱").fill("自動化測試工程師")
    page.get_by_label("部門").fill("品保部")
    page.get_by_label("地點").fill("台北市")

    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-modal")).to_be_hidden()
    expect(page.locator("#job-count")).to_have_text("4")
    expect(page.locator("#job-list")).to_contain_text("自動化測試工程師")

def test_search_job(page: Page):
    search_input = page.get_by_placeholder("搜尋職稱、部門或地點...")

    # Search for 'Backend'
    search_input.fill("Backend")
    expect(page.locator("#job-count")).to_have_text("1")
    expect(page.locator("#job-list")).to_contain_text("Backend")

    # Search for '設計部'
    search_input.fill("設計部")
    expect(page.locator("#job-count")).to_have_text("1")
    expect(page.locator("#job-list")).to_contain_text("UI/UX 設計師")

    # Search for non-existent
    search_input.fill("不存在的職缺")
    expect(page.locator("#job-count")).to_have_text("0")

def test_edit_job(page: Page):
    # Edit the first job (Backend)
    first_job_edit_btn = page.locator("#job-list .edit-btn").first
    first_job_edit_btn.click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")
    page.get_by_label("職稱").fill("資深 Backend 工程師 (Updated)")
    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-list")).to_contain_text("資深 Backend 工程師 (Updated)")
    expect(page.locator("#job-count")).to_have_text("3")

def test_delete_job(page: Page):
    # Handle the confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    # Delete the first job
    initial_count = page.locator("#job-count").inner_text()
    page.locator("#job-list .delete-btn").first.click()

    expect(page.locator("#job-count")).to_have_text(str(int(initial_count) - 1))
