import pytest
from playwright.sync_api import Page, expect

@pytest.fixture(autouse=True)
def setup(page: Page):
    # Ensure a clean state by clearing localStorage before each test
    page.goto("http://localhost:3000")
    page.evaluate("localStorage.clear()")
    page.reload()

def test_initial_render(page: Page):
    expect(page.locator("#job-list li")).to_have_count(3)
    expect(page.get_by_text("資深軟體工程師 (Backend)")).to_be_visible()
    expect(page.locator("#job-count")).to_have_text("3")

def test_add_job(page: Page):
    page.get_by_role("button", name="+ 新增職缺").click()
    page.get_by_label("職稱", exact=True).fill("測試工程師")
    page.get_by_label("部門", exact=True).fill("品保部")
    page.get_by_label("地點", exact=True).fill("新竹")
    page.get_by_role("button", name="儲存").click()

    expect(page.get_by_text("測試工程師")).to_be_visible()
    expect(page.locator("#job-count")).to_have_text("4")

def test_search_jobs(page: Page):
    search_input = page.get_by_placeholder("搜尋職稱、部門...")
    search_input.fill("Backend")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-count")).to_have_text("1 / 3")

    search_input.fill("研發部")
    expect(page.locator("#job-list li")).to_have_count(1)

    search_input.fill("不存在的職缺")
    expect(page.locator("#job-list li")).to_have_count(0)
    expect(page.locator("#job-count")).to_have_text("0 / 3")

def test_edit_job(page: Page):
    # Edit the first job
    page.locator("#job-list li").first.get_by_role("button", name="編輯").click()
    expect(page.get_by_text("編輯職缺")).to_be_visible()

    page.get_by_label("職稱", exact=True).fill("資深後端工程師")
    page.get_by_role("button", name="儲存").click()

    expect(page.get_by_text("資深後端工程師")).to_be_visible()
    expect(page.get_by_text("資深軟體工程師 (Backend)")).not_to_be_visible()

def test_delete_job(page: Page):
    # Handle the confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    initial_count = page.locator("#job-list li").count()
    page.locator("#job-list li").first.get_by_role("button", name="刪除").click()

    expect(page.locator("#job-list li")).to_have_count(initial_count - 1)
    expect(page.locator("#job-count")).to_have_text(str(initial_count - 1))
