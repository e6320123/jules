import pytest
from playwright.sync_api import Page, expect

def test_dashboard_title(page: Page, base_url: str):
    page.goto(base_url)
    expect(page).to_have_title("職缺管理面板")
    expect(page.get_by_text("HR 管理系統")).to_be_visible()

def test_add_job(page: Page, base_url: str):
    page.goto(base_url)
    page.get_by_role("button", name="+ 新增職缺").click()

    expect(page.locator("#modal-title")).to_have_text("新增職缺")

    page.get_by_label("職稱", exact=True).fill("測試工程師")
    page.get_by_label("部門", exact=True).fill("QA部")
    page.get_by_label("地點", exact=True).fill("台中市")

    page.get_by_role("button", name="儲存").click()

    expect(page.get_by_text("測試工程師")).to_be_visible()
    expect(page.get_by_text("QA部 · 台中市")).to_be_visible()

def test_edit_job(page: Page, base_url: str):
    page.goto(base_url)
    # Edit the first default job
    first_job = page.locator("#job-list li").first
    first_job.get_by_role("button", name="編輯").click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")

    page.get_by_label("職稱", exact=True).fill("已修改的職稱")
    page.get_by_role("button", name="儲存").click()

    expect(page.get_by_text("已修改的職稱")).to_be_visible()

def test_search_job(page: Page, base_url: str):
    page.goto(base_url)
    search_input = page.get_by_placeholder("搜尋職稱、部門或地點...")

    # Search for something that doesn't exist
    search_input.fill("不存在的職位")
    expect(page.locator("#job-list li")).to_have_count(0)
    expect(page.locator("#job-count")).to_have_text("0")

    # Search for 'UI/UX' (one of the default jobs)
    search_input.fill("UI/UX")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.get_by_text("UI/UX 設計師")).to_be_visible()

def test_delete_job(page: Page, base_url: str):
    page.goto(base_url)

    # Initial count might be different depending on previous tests if not isolated,
    # but here page.goto resets the localStorage context in standard Playwright setup usually?
    # Actually, in this simple setup, it depends on how localStorage is handled.

    # Count initial jobs
    initial_count = page.locator("#job-list li").count()

    # Set up dialog handler for confirm
    page.on("dialog", lambda dialog: dialog.accept())

    # Delete the first job
    page.locator("#job-list li").first.get_by_role("button", name="刪除").click()

    # Check count decreased
    expect(page.locator("#job-list li")).to_have_count(initial_count - 1)
