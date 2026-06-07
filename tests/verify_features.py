import pytest
import re
from playwright.sync_api import Page, expect

def test_job_dashboard_features(page: Page):
    # 1. 導向首頁
    page.goto("/")

    # 確認頁面標題與初始狀態
    expect(page).to_have_title("職缺管理面板")
    initial_count_text = page.locator("#job-count").inner_text()
    initial_count = int(initial_count_text)

    # 2. 測試新增職缺
    page.click("#add-job-btn")
    page.fill("#job-title", "測試專員")
    page.fill("#job-dept", "品保部")
    page.fill("#job-loc", "台中市")
    page.click("#save-job")

    # 驗證數量增加
    expect(page.locator("#job-count")).to_have_text(str(initial_count + 1))
    expect(page.locator("#job-list")).to_contain_text("測試專員")

    # 3. 測試搜尋功能
    page.fill("#search-input", "測試專員")
    # 應該只剩下這一個
    expect(page.locator("#job-count")).to_have_text("1")

    page.fill("#search-input", "不存在的職缺")
    expect(page.locator("#job-count")).to_have_text("0")

    # 清除搜尋
    page.fill("#search-input", "")
    expect(page.locator("#job-count")).to_have_text(str(initial_count + 1))

    # 4. 測試編輯功能
    # 找到剛剛新增的職缺並點擊編輯
    job_item = page.locator("li", has_text="測試專員")
    job_item.locator(".edit-btn").click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")
    page.fill("#job-title", "自動化工程師")
    page.click("#save-job")

    expect(page.locator("#job-list")).to_contain_text("自動化工程師")
    expect(page.locator("#job-list")).not_to_contain_text("測試專員")

    # 5. 測試刪除功能
    # 監聽對話框並自動接受 (confirm)
    page.on("dialog", lambda dialog: dialog.accept())

    final_job_item = page.locator("li", has_text="自動化工程師")
    final_job_item.locator(".delete-btn").click()

    # 驗證數量回到初始值
    expect(page.locator("#job-count")).to_have_text(str(initial_count))
    expect(page.locator("#job-list")).not_to_contain_text("自動化工程師")
