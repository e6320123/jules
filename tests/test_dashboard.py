import pytest
from playwright.sync_api import Page, expect

def test_dashboard_initial_state(page: Page, base_url: str):
    page.goto(base_url)
    expect(page.locator("h1")).to_contain_text("職缺管理面板")
    # DEFAULT_JOBS has 3 items
    expect(page.locator("#job-count")).to_have_text("3")

def test_search_functionality(page: Page, base_url: str):
    page.goto(base_url)
    search_input = page.get_by_placeholder("搜尋職稱或部門...")

    # Search by title
    search_input.fill("Backend")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-count")).to_have_text("1")

    # Search by dept
    search_input.fill("設計部")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-count")).to_have_text("1")

    # Non-existent search
    search_input.fill("NonExistent")
    expect(page.locator("#job-list li")).to_have_count(0)
    expect(page.locator("#job-count")).to_have_text("0")

def test_add_job(page: Page, base_url: str):
    page.goto(base_url)
    page.get_by_role("button", name="+ 新增職缺").click()

    page.get_by_label("職稱").fill("QA 工程師")
    page.get_by_label("部門").fill("品質保證部")
    page.get_by_label("地點").fill("台中市")

    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-list")).to_contain_text("QA 工程師")
    expect(page.locator("#job-count")).to_have_text("4")

def test_edit_job(page: Page, base_url: str):
    page.goto(base_url)

    # Click edit on the first job (Senior Backend)
    first_job = page.locator("#job-list li").first
    first_job.get_by_role("button", name="編輯").click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")

    page.get_by_label("職稱").fill("資深後端工程師 (Python)")
    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-list")).to_contain_text("資深後端工程師 (Python)")
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師 (Backend)")

def test_delete_job(page: Page, base_url: str):
    page.goto(base_url)

    # Handle the confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    initial_count = page.locator("#job-list li").count()

    # Click delete on the first job
    page.locator("#job-list li").first.get_by_role("button", name="刪除").click()

    expect(page.locator("#job-list li")).to_have_count(initial_count - 1)
    expect(page.locator("#job-count")).to_have_text(str(initial_count - 1))
