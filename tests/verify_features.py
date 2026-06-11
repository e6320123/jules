import pytest
import re
from playwright.sync_api import Page, expect

def test_dashboard_title(page: Page, base_url: str):
    page.goto(base_url)
    expect(page).to_have_title("職缺管理面板")
    expect(page.get_by_text("HR 管理系統")).to_be_visible()

def test_add_job(page: Page, base_url: str):
    page.goto(base_url)

    # 點擊新增按鈕
    page.get_by_role("button", name="+ 新增職缺").click()

    # 填寫表單
    page.get_by_label("職稱").fill("自動化測試工程師")
    page.get_by_label("部門").fill("品質保證部")
    page.get_by_label("地點").fill("遠端")
    page.get_by_label("職位類型").select_option("約聘")
    page.get_by_label("狀態").select_option("徵才中")

    # 儲存
    page.get_by_role("button", name="儲存", exact=True).click()

    # 驗證是否出現在列表中
    expect(page.get_by_text("自動化測試工程師")).to_be_visible()
    expect(page.get_by_text("品質保證部 · 遠端 · 約聘")).to_be_visible()

def test_search_job(page: Page, base_url: str):
    page.goto(base_url)

    # 預設應該有 3 個職缺 (DEFAULT_JOBS)
    expect(page.locator("#job-list li")).to_have_count(3)

    # 搜尋 "Backend"
    search_input = page.get_by_placeholder("搜尋職稱、部門或地點...")
    search_input.fill("Backend")

    # 應該只剩下 1 個
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.get_by_text("資深軟體工程師 (Backend)")).to_be_visible()

    # 清空搜尋
    search_input.fill("")
    expect(page.locator("#job-list li")).to_have_count(3)

def test_edit_job(page: Page, base_url: str):
    page.goto(base_url)

    # 點擊第一個職缺的編輯按鈕
    first_job = page.locator("#job-list li").first
    first_job.get_by_role("button", name="編輯").click()

    # 修改職稱
    page.get_by_label("職稱").fill("資深後端開發者")
    page.get_by_label("狀態").select_option("暫停中")

    # 儲存
    page.get_by_role("button", name="儲存", exact=True).click()

    # 驗證變更
    updated_job = page.locator("#job-list li", has_text="資深後端開發者")
    expect(updated_job).to_be_visible()
    expect(updated_job.get_by_text("暫停中")).to_be_visible()

def test_delete_job(page: Page, base_url: str):
    page.goto(base_url)

    # 獲取初始數量
    initial_count = page.locator("#job-list li").count()

    # 監聽對話框並自動接受
    page.on("dialog", lambda dialog: dialog.accept())

    # 點擊最後一個職缺的刪除按鈕
    last_job = page.locator("#job-list li").last
    last_job.get_by_role("button", name="刪除").click()

    # 驗證數量減少
    expect(page.locator("#job-list li")).to_have_count(initial_count - 1)
