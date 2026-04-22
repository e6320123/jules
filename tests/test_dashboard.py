import pytest
from playwright.sync_api import Page, expect

@pytest.fixture(autouse=True)
def setup(page: Page):
    # 設定 localStorage 以確保測試環境一致
    page.goto("/")
    page.evaluate("localStorage.clear()")
    page.reload()

def test_add_job(page: Page):
    page.goto("/")
    page.get_by_role("button", name="+ 新增職缺").click()

    page.get_by_label("職稱").fill("測試工程師")
    page.get_by_label("部門").fill("測試部")
    page.get_by_label("地點").fill("台北")
    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-list")).to_contain_text("測試工程師")
    expect(page.locator("#job-list")).to_contain_text("測試部")
    expect(page.locator("#job-count")).to_have_text("4")

def test_search_job(page: Page):
    page.goto("/")
    # 預設有 3 個職缺
    search_input = page.get_by_label("搜尋職缺")
    search_input.fill("Backend")

    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師 (Backend)")
    expect(page.locator("#job-list")).not_to_contain_text("產品經理 (Mobile)")
    expect(page.locator("#job-count")).to_have_text("1")

def test_edit_job(page: Page):
    page.goto("/")
    # 點擊第一個編輯按鈕 (Backend)
    page.locator(".edit-btn").first.click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")
    page.get_by_label("職稱").fill("後端開發大師")
    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-list")).to_contain_text("後端開發大師")
    expect(page.locator("#job-list")).not_to_contain_text("(Backend)")

def test_delete_job(page: Page):
    page.goto("/")
    # 監聽並接受確認對話框
    page.on("dialog", lambda dialog: dialog.accept())

    initial_count = page.locator(".delete-btn").count()
    page.locator(".delete-btn").first.click()

    expect(page.locator(".delete-btn")).to_have_count(initial_count - 1)
    expect(page.locator("#job-count")).to_have_text(str(initial_count - 1))
