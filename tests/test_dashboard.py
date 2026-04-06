import pytest
from playwright.sync_api import Page, expect

def test_add_job(page: Page, base_url: str):
    page.goto(base_url)

    # 點擊新增按鈕
    page.click("#add-job-btn")

    # 填寫資料
    page.fill("#job-title", "QA 工程師")
    page.fill("#job-dept", "測試部")
    page.fill("#job-loc", "台北市")
    page.select_option("#job-type", "全職")
    page.select_option("#job-status", "徵才中")

    # 儲存
    page.click("#save-job")

    # 驗證列表是否出現新職缺
    expect(page.get_by_text("QA 工程師")).to_be_visible()
    expect(page.get_by_text("測試部 · 台北市 · 全職")).to_be_visible()

def test_edit_job(page: Page, base_url: str):
    page.goto(base_url)

    # 點擊第一個編輯按鈕
    page.locator(".edit-btn").first.click()

    # 修改職稱
    page.fill("#job-title", "資深工程師 (Edited)")
    page.select_option("#job-status", "暫停中")

    # 儲存
    page.click("#save-job")

    # 驗證是否更新
    expect(page.get_by_text("資深工程師 (Edited)")).to_be_visible()
    # 使用更精確的定位器以避免 strict mode violation
    expect(page.locator("#job-list").get_by_text("暫停中").first).to_be_visible()

def test_delete_job(page: Page, base_url: str):
    page.goto(base_url)

    # 獲取初始數量
    initial_count_text = page.locator("#job-count").inner_text()
    initial_count = int(initial_count_text)

    # 處理 confirm dialog 並刪除
    page.on("dialog", lambda dialog: dialog.accept())
    page.locator(".delete-btn").first.click()

    # 驗證數量是否減少
    expect(page.locator("#job-count")).to_have_text(str(initial_count - 1))
