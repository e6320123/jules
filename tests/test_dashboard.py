import pytest
from playwright.sync_api import Page, expect

def test_dashboard_basic_rendering(page: Page):
    page.goto("/")
    expect(page).to_have_title("職缺管理面板")
    expect(page.locator("h1")).to_have_text("職缺管理面板")
    # Check if default jobs are rendered
    expect(page.locator("#job-list li")).to_have_count(3)

def test_search_functionality(page: Page):
    page.goto("/")
    search_input = page.locator("#search-input")

    # Search by title
    search_input.fill("Backend")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-count")).to_have_text("1 / 3")

    # Search by department
    search_input.fill("產品部")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-count")).to_have_text("1 / 3")

    # Clear search
    search_input.fill("")
    expect(page.locator("#job-list li")).to_have_count(3)

def test_add_job(page: Page):
    page.goto("/")
    page.click("#add-job-btn")

    expect(page.locator("#modal-title")).to_have_text("新增職缺")

    page.fill("#job-title", "測試工程師")
    page.fill("#job-dept", "品保部")
    page.fill("#job-loc", "台中市")
    page.select_option("#job-status", "徵才中")

    page.click("#save-job")

    expect(page.locator("#job-list li")).to_have_count(4)
    expect(page.get_by_text("測試工程師")).to_be_visible()

def test_edit_job(page: Page):
    page.goto("/")
    # Edit the first job
    first_job_edit_btn = page.locator(".edit-btn").first
    first_job_edit_btn.click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")

    page.fill("#job-title", "資深軟體工程師 (Updated)")
    page.select_option("#job-status", "暫停中")

    page.click("#save-job")

    expect(page.get_by_text("資深軟體工程師 (Updated)")).to_be_visible()
    # Check status badge color/text if possible, or just text
    expect(page.get_by_text("暫停中").first).to_be_visible()

def test_delete_job(page: Page):
    page.goto("/")
    initial_count = 3

    # Handle the dialog
    page.on("dialog", lambda dialog: dialog.accept())

    # Delete the first job
    page.locator(".delete-btn").first.click()

    expect(page.locator("#job-list li")).to_have_count(initial_count - 1)
