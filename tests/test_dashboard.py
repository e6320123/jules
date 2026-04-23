import pytest
from playwright.sync_api import Page, expect

def test_dashboard_initial_state(page: Page):
    page.goto("/")
    expect(page.locator("#job-list")).to_be_visible()
    # Check default jobs
    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師 (Backend)")
    expect(page.locator("#job-list")).to_contain_text("產品經理 (Mobile)")
    expect(page.locator("#job-list")).to_contain_text("UI/UX 設計師")

def test_search_functionality(page: Page):
    page.goto("/")
    search_input = page.locator("#search-input")
    search_input.fill("Backend")
    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師 (Backend)")
    expect(page.locator("#job-list")).not_to_contain_text("產品經理 (Mobile)")

    search_input.fill("研發部")
    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師 (Backend)")

    search_input.fill("NonExistent")
    expect(page.locator("#job-count")).to_have_text("0")

def test_add_job(page: Page):
    page.goto("/")
    page.click("#add-job-btn")
    expect(page.locator("#modal-title")).to_have_text("新增職缺")

    page.fill("#job-title", "測試職缺")
    page.fill("#job-dept", "測試部")
    page.fill("#job-loc", "測試地")
    page.select_option("#job-status", "徵才中")
    page.click("#save-job")

    expect(page.locator("#job-list")).to_contain_text("測試職缺")
    expect(page.locator("#job-list")).to_contain_text("測試部")

def test_edit_job(page: Page):
    page.goto("/")
    # Click the first edit button
    page.locator(".edit-btn").first.click()
    expect(page.locator("#modal-title")).to_have_text("編輯職缺")

    page.fill("#job-title", "已編輯職稱")
    page.select_option("#job-status", "已關閉")
    page.click("#save-job")

    expect(page.locator("#job-list")).to_contain_text("已編輯職稱")
    expect(page.locator("#job-list").get_by_text("已關閉")).to_be_visible()

def test_delete_job(page: Page):
    page.goto("/")
    initial_count_text = page.inner_text("#job-count")
    initial_count = int(initial_count_text)

    # Handle the confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())
    page.locator(".delete-btn").first.click()

    expect(page.locator("#job-count")).to_have_text(str(initial_count - 1))
