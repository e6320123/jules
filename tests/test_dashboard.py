import pytest
from playwright.sync_api import Page, expect

def test_dashboard_basic_load(page: Page, base_url: str):
    page.goto(base_url)
    expect(page).to_have_title("職缺管理面板")
    expect(page.get_by_role("heading", name="職缺管理面板")).to_be_visible()

def test_add_job(page: Page, base_url: str):
    page.goto(base_url)
    page.get_by_role("button", name="+ 新增職缺").click()

    expect(page.locator("#modal-title")).to_have_text("新增職缺")

    # Use exact=True to avoid conflicts with search-input
    page.get_by_label("職稱", exact=True).fill("自動化測試工程師")
    page.get_by_label("部門", exact=True).fill("QA部")
    page.get_by_label("地點", exact=True).fill("台北市")

    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-list")).to_contain_text("自動化測試工程師")
    expect(page.locator("#job-list")).to_contain_text("QA部")

def test_search_job(page: Page, base_url: str):
    page.goto(base_url)
    # Ensure UI/UX 設計師 is there initially
    expect(page.locator("#job-list")).to_contain_text("UI/UX 設計師")

    page.get_by_placeholder("搜尋職務或部門...").fill("Backend")

    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師 (Backend)")
    expect(page.locator("#job-list")).not_to_contain_text("UI/UX 設計師")

def test_edit_job(page: Page, base_url: str):
    page.goto(base_url)
    # Click edit on the first job (資深軟體工程師 (Backend))
    job_item = page.locator("#job-list li").filter(has_text="資深軟體工程師 (Backend)")
    job_item.get_by_role("button", name="編輯").click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")
    page.get_by_label("職稱", exact=True).fill("資深後端工程師 (Updated)")
    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-list")).to_contain_text("資深後端工程師 (Updated)")
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師 (Backend)")

def test_delete_job_cancel(page: Page, base_url: str):
    page.goto(base_url)
    job_count_before = page.locator("#job-count").inner_text()

    # Handle dialog: cancel
    page.on("dialog", lambda dialog: dialog.dismiss())

    job_item = page.locator("#job-list li").first
    job_item.get_by_role("button", name="刪除").click()

    expect(page.locator("#job-count")).to_have_text(job_count_before)

def test_delete_job_confirm(page: Page, base_url: str):
    page.goto(base_url)
    # Ensure there's a job to delete
    expect(page.locator("#job-list li")).to_have_count(3)

    # Handle dialog: accept
    page.on("dialog", lambda dialog: dialog.accept())

    job_item = page.locator("#job-list li").filter(has_text="產品經理 (Mobile)")
    job_item.get_by_role("button", name="刪除").click()

    expect(page.locator("#job-list li")).to_have_count(2)
    expect(page.locator("#job-list")).not_to_contain_text("產品經理 (Mobile)")
