import pytest
from playwright.sync_api import Page, expect

@pytest.fixture(scope="function", autouse=True)
def setup(page: Page, base_url: str):
    page.goto(base_url)
    # 清除 localStorage 以確保測試環境乾淨
    page.evaluate("localStorage.clear()")
    page.reload()

def test_add_job(page: Page):
    page.get_by_role("button", name="+ 新增職缺").click()
    page.get_by_label("職稱", exact=True).fill("自動化測試工程師")
    page.get_by_label("部門").fill("測試部")
    page.get_by_label("地點").fill("遠端")
    page.get_by_label("職位類型").select_option("全職")
    page.get_by_label("狀態", exact=True).select_option("徵才中")
    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-list")).to_contain_text("自動化測試工程師")
    expect(page.locator("#job-count")).to_contain_text("4") # 3 default + 1 new

def test_search_job(page: Page):
    search_input = page.get_by_placeholder("搜尋職稱...")
    search_input.fill("Backend")

    expect(page.locator("#job-list")).to_contain_text("Backend")
    expect(page.locator("#job-list")).not_to_contain_text("UI/UX 設計師")
    expect(page.locator("#job-count")).to_contain_text("1")

def test_filter_job(page: Page):
    status_filter = page.get_by_label("按狀態篩選")
    status_filter.select_option("暫停中")

    expect(page.locator("#job-list")).to_contain_text("暫停中")
    expect(page.locator("#job-list")).not_to_contain_text("徵才中")
    expect(page.locator("#job-count")).to_contain_text("1")

def test_edit_job(page: Page):
    # 編輯第一個職缺 (資深軟體工程師 (Backend))
    page.locator("#job-list li").first.get_by_role("button", name="編輯").click()

    page.get_by_label("職稱", exact=True).fill("已修改的職稱")
    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-list")).to_contain_text("已修改的職稱")
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師 (Backend)")

def test_delete_job(page: Page):
    # 處理確認對話框
    page.on("dialog", lambda dialog: dialog.accept())

    initial_count = page.locator("#job-count").inner_text()
    page.locator("#job-list li").first.get_by_role("button", name="刪除").click()

    expect(page.locator("#job-count")).to_contain_text(str(int(initial_count) - 1))
