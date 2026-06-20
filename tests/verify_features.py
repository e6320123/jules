import pytest
import re
from playwright.sync_api import Page, expect

def test_dashboard_basic_render(page: Page, base_url: str):
    page.goto(base_url)
    expect(page).to_have_title("職缺管理面板")
    expect(page.get_by_text("HR 管理系統")).to_be_visible()
    expect(page.locator("#job-list li")).to_have_count(3)

def test_add_job(page: Page, base_url: str):
    page.goto(base_url)
    page.get_by_role("button", name="+ 新增職缺").click()

    expect(page.locator("#modal-title")).to_have_text("新增職缺")

    page.get_by_label("職稱").fill("自動化測試工程師")
    page.get_by_label("部門").fill("QA 部門")
    page.get_by_label("地點").fill("遠端")
    page.get_by_label("職位類型").select_option("約聘")
    page.get_by_label("狀態").select_option("徵才中")

    page.get_by_role("button", name="儲存職缺").click()

    expect(page.locator("#job-modal")).to_be_hidden()
    expect(page.get_by_text("自動化測試工程師")).to_be_visible()
    expect(page.get_by_text("QA 部門")).to_be_visible()
    expect(page.locator("#job-count")).to_have_text("4")

def test_search_job(page: Page, base_url: str):
    page.goto(base_url)
    search_input = page.get_by_placeholder("搜尋職稱、部門...")

    # Search by title
    search_input.fill("Backend")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.get_by_text("資深軟體工程師 (Backend)")).to_be_visible()

    # Search by dept
    search_input.fill("產品部")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.get_by_text("產品經理 (Mobile)")).to_be_visible()

    # Filter by status
    search_input.fill("")
    page.get_by_role("combobox", name="status-filter").select_option("暫停中")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.get_by_text("產品經理 (Mobile)")).to_be_visible()

def test_edit_job(page: Page, base_url: str):
    page.goto(base_url)

    # Click edit for the first job (Backend)
    # Using locator to narrow down the specific job's edit button
    job_item = page.locator("#job-list li").filter(has_text="資深軟體工程師 (Backend)")
    job_item.get_by_title("編輯").click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")
    expect(page.locator("#job-title")).to_have_value("資深軟體工程師 (Backend)")

    # Update fields
    page.locator("#job-title").fill("資深後端架構師")
    page.locator("#job-status").select_option("已結束")

    page.get_by_role("button", name="儲存職缺").click()

    expect(page.locator("#job-modal")).to_be_hidden()
    expect(page.get_by_text("資深後端架構師")).to_be_visible()
    # Scoping to job list to avoid conflict with dropdown options
    expect(page.locator("#job-list").get_by_text("已結束")).to_be_visible()

def test_delete_job(page: Page, base_url: str):
    page.goto(base_url)

    # Handle the confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    initial_count = page.locator("#job-list li").count()

    # Delete UI/UX Designer
    job_item = page.locator("#job-list li").filter(has_text="UI/UX 設計師")
    job_item.get_by_title("刪除").click()

    expect(page.locator("#job-list li")).to_have_count(initial_count - 1)
    expect(page.get_by_text("UI/UX 設計師")).not_to_be_visible()
    expect(page.locator("#job-count")).to_have_text(str(initial_count - 1))
