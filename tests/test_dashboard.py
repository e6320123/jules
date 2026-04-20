import pytest
from playwright.sync_api import Page, expect

@pytest.fixture(autouse=True)
def setup(page: Page, base_url: str):
    page.goto(base_url)
    # Clear localStorage to ensure a clean state
    page.evaluate("localStorage.clear()")
    page.reload()

def test_search_filtering(page: Page):
    """測試關鍵字搜尋與即時過濾功能"""
    # 預設有 3 個職缺 (DEFAULT_JOBS)
    expect(page.locator("#job-count")).to_have_text("3")

    # 搜尋 "Backend" (職稱)
    search_input = page.locator("#search-input")
    search_input.fill("Backend")
    expect(page.locator("#job-count")).to_have_text("1")
    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師 (Backend)")

    # 搜尋 "設計部" (部門)
    search_input.fill("設計部")
    expect(page.locator("#job-count")).to_have_text("1")
    expect(page.locator("#job-list")).to_contain_text("UI/UX 設計師")

    # 搜尋不存在的關鍵字
    search_input.fill("不存在的職缺")
    expect(page.locator("#job-count")).to_have_text("0")
    expect(page.locator("#job-list")).to_be_empty()

def test_add_edit_delete_workflow(page: Page):
    """測試「新增職缺 -> 編輯職缺 -> 刪除職缺」的完整流程"""

    # 1. 新增職缺
    page.click("#add-job-btn")
    page.fill("#job-title", "測試工程師")
    page.fill("#job-dept", "測試部")
    page.fill("#job-loc", "台中市")
    page.click("#save-job")

    expect(page.locator("#job-count")).to_have_text("4")
    expect(page.locator("#job-list")).to_contain_text("測試工程師")

    # 2. 編輯剛新增的職缺
    job_item = page.locator("li", has_text="測試工程師")
    job_item.locator(".edit-btn").click()

    expect(page.locator("#job-modal h3")).to_have_text("編輯職缺")
    page.fill("#job-title", "資深架構師")  # 使用完全不同的標題避免子字串匹配問題
    page.click("#save-job")

    expect(page.locator("#job-list")).to_contain_text("資深架構師")
    expect(page.locator("#job-list")).not_to_contain_text("測試工程師")

    # 3. 刪除該職缺
    page.on("dialog", lambda dialog: dialog.accept())
    job_item = page.locator("li", has_text="資深架構師")
    job_item.locator(".delete-btn").click()

    expect(page.locator("#job-count")).to_have_text("3")
    expect(page.locator("#job-list")).not_to_contain_text("資深架構師")
