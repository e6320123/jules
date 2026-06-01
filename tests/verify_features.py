import pytest
from playwright.sync_api import Page, expect

@pytest.fixture(scope="function", autouse=True)
def before_each(page: Page, base_url: str):
    page.goto(base_url)
    # Clear localStorage to have a clean state if needed,
    # but here we rely on default jobs if empty.
    page.evaluate("localStorage.clear()")
    page.reload()

def test_add_job(page: Page):
    page.get_by_role("button", name="+ 新增職缺").click()
    page.get_by_label("職稱").fill("自動化測試工程師")
    page.get_by_label("部門").fill("QA部")
    page.get_by_label("地點").fill("台北市")
    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-list")).to_contain_text("自動化測試工程師")
    expect(page.locator("#job-list")).to_contain_text("QA部")
    expect(page.locator("#job-count")).to_have_text("4")

def test_search_job(page: Page):
    # Default jobs: Backend, Mobile, UI/UX
    search_input = page.get_by_placeholder("搜尋職稱、部門或地點...")
    search_input.fill("Backend")

    expect(page.locator("#job-list")).to_contain_text("Backend")
    expect(page.locator("#job-list")).not_to_contain_text("Mobile")
    expect(page.locator("#job-count")).to_have_text("1")

    search_input.fill("設計部")
    expect(page.locator("#job-list")).to_contain_text("UI/UX")
    expect(page.locator("#job-count")).to_have_text("1")

def test_edit_job(page: Page):
    # Edit the first job (Backend)
    # Backend is usually at the top or based on order.
    # Let's find by text to be sure.
    job_item = page.locator("li", has_text="Backend")
    job_item.get_by_role("button", name="編輯").click()

    expect(page.get_by_label("職稱")).to_have_value("資深軟體工程師 (Backend)")
    page.get_by_label("職稱").fill("資深後端開發者")
    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-list")).to_contain_text("資深後端開發者")
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師 (Backend)")

def test_delete_job(page: Page):
    # Handle the confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    initial_count = int(page.locator("#job-count").inner_text())
    page.locator("li").first.get_by_role("button", name="刪除").click()

    expect(page.locator("#job-count")).to_have_text(str(initial_count - 1))
