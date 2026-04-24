import pytest
from playwright.sync_api import Page, expect

def test_dashboard_title(page: Page, base_url: str):
    page.goto(base_url)
    expect(page).to_have_title("職缺管理面板")

def test_add_job(page: Page, base_url: str):
    page.goto(base_url)
    page.click("#add-job-btn")

    page.fill("#job-title", "測試工程師")
    page.fill("#job-dept", "測試部")
    page.fill("#job-loc", "遠端")
    page.click("#save-job")

    expect(page.locator("#job-list")).to_contain_text("測試工程師")
    expect(page.locator("#job-list")).to_contain_text("測試部")

def test_search_job(page: Page, base_url: str):
    page.goto(base_url)
    # Ensure default jobs are there
    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師")

    page.fill("#search-input", "產品經理")
    expect(page.locator("#job-list")).to_contain_text("產品經理")
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師")

def test_edit_job(page: Page, base_url: str):
    page.goto(base_url)

    # Click edit on the first job (資深軟體工程師)
    page.locator(".edit-btn").first.click()

    # Modal should open with data
    expect(page.locator("#modal-title")).to_have_text("編輯職缺")
    page.fill("#job-title", "資深後端工程師")
    page.click("#save-job")

    expect(page.locator("#job-list")).to_contain_text("資深後端工程師")
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師 (Backend)")

def test_delete_job(page: Page, base_url: str):
    page.goto(base_url)

    # Setup dialog handler to accept the confirm dialog
    page.on("dialog", lambda dialog: dialog.accept())

    job_count_before = page.locator("#job-list li").count()
    page.locator(".delete-btn").first.click()

    # Wait for change
    expect(page.locator("#job-list li")).to_have_count(job_count_before - 1)
