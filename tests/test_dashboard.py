import pytest
from playwright.sync_api import Page, expect

def test_dashboard_basic_load(page: Page, base_url: str):
    page.goto(base_url)
    expect(page).to_have_title("職缺管理面板")
    expect(page.locator("h1")).to_have_text("職缺管理面板")

def test_add_job(page: Page, base_url: str):
    page.goto(base_url)
    page.get_by_role("button", name="+ 新增職缺").click()

    # Fill form
    modal = page.locator("#job-modal")
    modal.get_by_placeholder("職稱", exact=True).fill("測試工程師")
    modal.get_by_placeholder("部門", exact=True).fill("品質保證部")
    modal.get_by_placeholder("地點", exact=True).fill("台中市")
    modal.get_by_role("combobox").select_option("徵才中")

    modal.get_by_role("button", name="儲存").click()

    # Verify
    expect(page.locator("#job-list")).to_contain_text("測試工程師")
    expect(page.locator("#job-list")).to_contain_text("品質保證部")
    # Initial 3 + 1 new = 4
    expect(page.locator("#job-count")).to_have_text("4")

def test_edit_job(page: Page, base_url: str):
    page.goto(base_url)

    # Find the first job and click edit
    first_job = page.locator("#job-list li").first
    first_job.get_by_role("button", name="編輯").click()

    # Verify modal is populated
    modal = page.locator("#job-modal")
    expect(modal.locator("#modal-title")).to_have_text("編輯職缺")

    # Edit values
    modal.get_by_placeholder("職稱", exact=True).fill("資深後端工程師 (Updated)")
    modal.get_by_role("button", name="儲存").click()

    # Verify update
    expect(page.locator("#job-list")).to_contain_text("資深後端工程師 (Updated)")

def test_search_job(page: Page, base_url: str):
    page.goto(base_url)

    search_input = page.get_by_placeholder("搜尋職稱、部門或地點...", exact=True)
    search_input.fill("研發部")

    # Should only show 1 job (from default data)
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-count")).to_have_text("1 / 3")

    search_input.fill("不存在的職缺")
    expect(page.locator("#job-list li")).to_have_count(0)
    expect(page.locator("#job-count")).to_have_text("0 / 3")

def test_delete_job(page: Page, base_url: str):
    page.goto(base_url)

    # Setup dialog handler
    page.on("dialog", lambda dialog: dialog.accept())

    initial_count = page.locator("#job-list li").count()

    # Click delete on the first item
    page.locator("#job-list li").first.get_by_role("button", name="刪除").click()

    # Verify count decreased
    expect(page.locator("#job-list li")).to_have_count(initial_count - 1)
