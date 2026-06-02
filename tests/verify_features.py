import pytest
from playwright.sync_api import Page, expect

def test_dashboard_initial_state(page: Page, base_url: str):
    page.goto(base_url)
    expect(page).to_have_title("職缺管理面板")
    expect(page.locator("nav")).to_contain_text("HR 管理系統")
    # 預設有 3 個職缺
    expect(page.locator("#job-count")).to_have_text("3")

def test_add_job(page: Page, base_url: str):
    page.goto(base_url)
    page.get_by_role("button", name="+ 新增職缺").click()

    # 填寫 Modal
    page.get_by_label("職稱", exact=True).fill("測試工程師")
    page.get_by_label("部門", exact=True).fill("QA部")
    page.get_by_label("地點", exact=True).fill("台中市")
    page.get_by_role("button", name="儲存").click()

    # 驗證新增成功
    expect(page.locator("#job-list")).to_contain_text("測試工程師")
    expect(page.locator("#job-count")).to_have_text("4")

def test_search_job(page: Page, base_url: str):
    page.goto(base_url)
    # 搜尋 "Backend"
    page.get_by_placeholder("搜尋職稱或部門...").fill("Backend")

    # 應該只剩一個
    expect(page.locator("#job-count")).to_have_text("1")
    expect(page.locator("#job-list")).to_contain_text("Backend")
    expect(page.locator("#job-list")).not_to_contain_text("產品經理")

def test_edit_job(page: Page, base_url: str):
    page.goto(base_url)

    # 點擊第一個職缺的編輯按鈕
    # 注意：我們使用父容器來定位，避免按鈕選取衝突
    first_job = page.locator("#job-list li").first
    first_job.get_by_role("button", name="編輯").click()

    # 驗證 Modal 標題變更
    expect(page.locator("#modal-title")).to_have_text("編輯職缺")

    # 修改職稱
    page.get_by_label("職稱", exact=True).fill("資深後端專家")
    page.get_by_role("button", name="儲存").click()

    # 驗證更新
    expect(page.locator("#job-list")).to_contain_text("資深後端專家")
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師 (Backend)")

def test_delete_job_cancel(page: Page, base_url: str):
    page.goto(base_url)

    # 監聽對話框並取消
    page.on("dialog", lambda dialog: dialog.dismiss())

    page.locator("#job-list li").first.get_by_role("button", name="刪除").click()

    # 數量應該不變
    expect(page.locator("#job-count")).to_have_text("3")

def test_delete_job_confirm(page: Page, base_url: str):
    page.goto(base_url)

    # 監聽對話框並確認
    page.on("dialog", lambda dialog: dialog.accept())

    page.locator("#job-list li").first.get_by_role("button", name="刪除").click()

    # 數量減少
    expect(page.locator("#job-count")).to_have_text("2")
