import pytest
from playwright.sync_api import Page, expect

def test_add_job(page: Page):
    page.goto("/")
    page.get_by_role("button", name="+ 新增職缺").click()

    page.get_by_label("職稱", exact=True).fill("QA 工程師")
    page.get_by_label("部門", exact=True).fill("測試部")
    page.get_by_label("地點", exact=True).fill("台中市")
    page.get_by_role("button", name="儲存").click()

    expect(page.get_by_text("QA 工程師")).to_be_visible()
    expect(page.get_by_text("測試部 · 台中市 · 全職")).to_be_visible()
    expect(page.get_by_text("共有 4 個職缺")).to_be_visible()

def test_search_job(page: Page):
    page.goto("/")
    # Initial jobs are 3
    search_input = page.get_by_placeholder("搜尋職稱、部門或地點...")
    search_input.fill("Backend")

    expect(page.get_by_text("資深軟體工程師 (Backend)")).to_be_visible()
    expect(page.get_by_text("1 / 3")).to_be_visible()

    search_input.fill("NonExistent")
    expect(page.get_by_text("0 / 3")).to_be_visible()

def test_edit_job(page: Page):
    page.goto("/")
    # Edit the first job
    first_job_row = page.locator("#job-list li").first
    first_job_row.get_by_role("button", name="編輯").click()

    page.get_by_label("職稱", exact=True).fill("資深軟體工程師 (Golang)")
    page.get_by_label("狀態", exact=True).select_option("已關閉")
    page.get_by_role("button", name="儲存").click()

    expect(page.get_by_text("資深軟體工程師 (Golang)")).to_be_visible()
    # Scoping to the list to avoid finding the modal option
    expect(page.locator("#job-list").get_by_text("已關閉")).to_be_visible()

def test_delete_job(page: Page):
    page.goto("/")
    # Initial jobs are 3
    expect(page.get_by_text("共有 3 個職缺")).to_be_visible()

    # Set up dialog handler
    page.on("dialog", lambda dialog: dialog.accept())

    # Delete the last job
    last_job_row = page.locator("#job-list li").last
    last_job_row.get_by_role("button", name="刪除").click()

    expect(page.get_by_text("共有 2 個職缺")).to_be_visible()
    expect(page.get_by_text("UI/UX 設計師")).not_to_be_visible()
