import re
import pytest
from playwright.sync_api import Page, expect

@pytest.fixture(autouse=True)
def setup(page: Page):
    # Go to the local server
    page.goto("/")

def test_dashboard_initial_state(page: Page):
    expect(page.locator("text=HR 管理系統")).to_be_visible()
    expect(page.locator("text=職缺管理面板")).to_be_visible()
    # Check default jobs are rendered
    expect(page.locator("text=資深軟體工程師 (Backend)")).to_be_visible()
    expect(page.locator("text=產品經理 (Mobile)")).to_be_visible()
    expect(page.locator("text=UI/UX 設計師")).to_be_visible()

def test_add_job(page: Page):
    page.click("#add-job-btn")
    expect(page.locator("#modal-title")).to_have_text("新增職缺")

    page.fill("#job-title", "測試工程師")
    page.fill("#job-dept", "測試部")
    page.fill("#job-loc", "台中市")
    page.select_option("#job-type", "全職")
    page.select_option("#job-status", "徵才中")

    page.click("#save-job")

    expect(page.locator("#job-modal")).to_be_hidden()
    expect(page.locator("text=測試工程師")).to_be_visible()
    expect(page.locator("text=測試部 · 台中市 · 全職")).to_be_visible()

def test_search_job(page: Page):
    page.fill("#search-input", "產品部")
    expect(page.locator("text=產品經理 (Mobile)")).to_be_visible()
    expect(page.locator("text=資深軟體工程師 (Backend)")).not_to_be_visible()

    page.fill("#search-input", "Backend")
    expect(page.locator("text=資深軟體工程師 (Backend)")).to_be_visible()
    expect(page.locator("text=產品經理 (Mobile)")).not_to_be_visible()

def test_edit_job(page: Page):
    # Find the edit button for "UI/UX 設計師"
    # Using event delegation, we just need to click the button with correct data-id
    # But for testing, let's find it by context
    job_row = page.locator("li", has_text="UI/UX 設計師")
    job_row.locator("button.edit-btn").click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")
    page.fill("#job-title", "資深 UI/UX 設計師")
    page.select_option("#job-status", "暫停中")

    page.click("#save-job")

    expect(page.locator("#job-modal")).to_be_hidden()
    expect(page.locator("text=資深 UI/UX 設計師")).to_be_visible()
    # Check if status badge updated
    expect(job_row.locator("text=暫停中")).to_be_visible()

def test_delete_job(page: Page):
    # Set up dialog handler
    page.on("dialog", lambda dialog: dialog.accept())

    job_count_before = page.locator("#job-count").inner_text()

    job_row = page.locator("li", has_text="資深軟體工程師 (Backend)")
    job_row.locator("button.delete-btn").click()

    expect(page.locator("text=資深軟體工程師 (Backend)")).not_to_be_visible()

    job_count_after = page.locator("#job-count").inner_text()
    assert int(job_count_after) == int(job_count_before) - 1
