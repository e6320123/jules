import pytest
from playwright.sync_api import Page, expect

def test_dashboard_initial_load(page: Page, base_url: str):
    page.goto(base_url)
    expect(page.locator("h1")).to_have_text("職缺管理面板")
    # Check default jobs are loaded
    expect(page.locator("#job-list li")).to_have_count(3)

def test_search_functionality(page: Page, base_url: str):
    page.goto(base_url)
    search_input = page.get_by_label("搜尋職缺或部門")

    # Search for "Backend"
    search_input.fill("Backend")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師 (Backend)")

    # Search for "設計部"
    search_input.fill("設計部")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-list")).to_contain_text("UI/UX 設計師")

def test_add_job(page: Page, base_url: str):
    page.goto(base_url)
    page.click("#add-job-btn")

    page.fill("#job-title", "測試工程師")
    page.fill("#job-dept", "QA部")
    page.fill("#job-loc", "台中市")
    page.click("#save-job")

    expect(page.locator("#job-list li")).to_have_count(4)
    expect(page.locator("#job-list")).to_contain_text("測試工程師")

def test_edit_job(page: Page, base_url: str):
    page.goto(base_url)

    # Click edit on the first job
    first_job_edit_btn = page.locator("#job-list li").first.get_by_role("button", name="編輯")
    first_job_edit_btn.click()

    # Update title
    page.fill("#job-title", "資深後端工程師")
    page.click("#save-job")

    expect(page.locator("#job-list")).to_contain_text("資深後端工程師")
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師 (Backend)")

def test_delete_job(page: Page, base_url: str):
    page.goto(base_url)

    # Count initial jobs
    initial_count = page.locator("#job-list li").count()

    # Click delete and handle confirmation
    page.once("dialog", lambda dialog: dialog.accept())
    page.locator("#job-list li").first.get_by_role("button", name="刪除").click()

    expect(page.locator("#job-list li")).to_have_count(initial_count - 1)
