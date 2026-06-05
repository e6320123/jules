import pytest
from playwright.sync_api import Page, expect

@pytest.fixture(autouse=True)
def setup(page: Page, base_url: str):
    page.goto(base_url)
    # Clear localStorage to have a clean state if needed,
    # but here we rely on DEFAULT_JOBS if empty
    page.evaluate("localStorage.clear()")
    page.reload()

def test_add_job(page: Page):
    page.get_by_role("button", name="+ 新增職缺").click()
    page.get_by_placeholder("職稱", exact=True).fill("測試工程師")
    page.get_by_placeholder("部門", exact=True).fill("測試部")
    page.get_by_placeholder("地點", exact=True).fill("台北")
    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-list")).to_contain_text("測試工程師")
    expect(page.locator("#job-count")).to_have_text("4")

def test_edit_job(page: Page):
    # Edit the first job
    first_job = page.locator("#job-list li").first
    first_job.get_by_role("button", name="編輯").click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")

    page.get_by_placeholder("職稱", exact=True).fill("已編輯的職稱")
    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-list")).to_contain_text("已編輯的職稱")

def test_delete_job(page: Page):
    page.on("dialog", lambda dialog: dialog.accept())

    initial_count = int(page.locator("#job-count").inner_text())
    page.locator("#job-list li").first.get_by_role("button", name="刪除").click()

    expect(page.locator("#job-count")).to_have_text(str(initial_count - 1))

def test_search_job(page: Page):
    page.get_by_placeholder("搜尋職稱、部門或地點...").fill("UI/UX")

    # Should only show UI/UX designer
    expect(page.locator("#job-list")).to_contain_text("UI/UX 設計師")
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師")
    expect(page.locator("#job-count")).to_have_text("1")
