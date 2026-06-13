import pytest
import re
from playwright.sync_api import Page, expect

def test_dashboard_initial_load(page: Page):
    page.goto("/")
    expect(page).to_have_title("職缺管理面板")
    expect(page.get_by_text("HR 管理系統")).to_be_visible()
    # Check default jobs
    expect(page.locator("#job-list li")).to_have_count(3)

def test_search_functionality(page: Page):
    page.goto("/")
    search_input = page.get_by_placeholder("搜尋職稱或部門...")

    # Search by title
    search_input.fill("Backend")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師 (Backend)")

    # Search by department
    search_input.fill("設計部")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-list")).to_contain_text("UI/UX 設計師")

    # No results
    search_input.fill("不存在的職位")
    expect(page.locator("#job-list li")).to_have_count(0)
    expect(page.locator("#job-count")).to_have_text("0")

def test_add_job(page: Page):
    page.goto("/")
    page.get_by_role("button", name="+ 新增職缺").click()

    expect(page.locator("#modal-title")).to_have_text("新增職缺")

    page.get_by_label("職稱").fill("測試職位")
    page.get_by_label("部門").fill("測試部門")
    page.get_by_label("地點").fill("遠端")
    page.get_by_label("職位類型").select_option("實習")
    page.get_by_label("狀態").select_option("徵才中")

    page.get_by_role("button", name="儲存", exact=True).click()

    # Verify new job appears
    expect(page.locator("#job-list")).to_contain_text("測試職位")
    expect(page.locator("#job-list")).to_contain_text("測試部門 · 遠端 · 實習")
    expect(page.locator("#job-count")).to_have_text("4")

def test_edit_job(page: Page):
    page.goto("/")

    # Click edit on the first job (Backend Engineer)
    first_job = page.locator("#job-list li").first
    first_job.get_by_role("button", name="編輯").click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")
    expect(page.locator("#job-title")).to_have_value("資深軟體工程師 (Backend)")

    # Update fields
    page.get_by_label("職稱").fill("資深後端工程師")
    page.get_by_label("狀態").select_option("已結束")

    page.get_by_role("button", name="儲存", exact=True).click()

    # Verify updates
    expect(page.locator("#job-list")).to_contain_text("資深後端工程師")
    expect(page.locator("#job-list")).to_contain_text("已結束")
    # Verify count remains same
    expect(page.locator("#job-count")).to_have_text("3")

def test_delete_job(page: Page):
    page.goto("/")

    # Setup dialog handler to accept deletion
    page.on("dialog", lambda dialog: dialog.accept())

    job_to_delete = "產品經理 (Mobile)"
    expect(page.locator("#job-list")).to_contain_text(job_to_delete)

    # Click delete on the specific job
    page.locator("#job-list li", has_text=job_to_delete).get_by_role("button", name="刪除").click()

    # Verify job is gone
    expect(page.locator("#job-list")).not_to_contain_text(job_to_delete)
    expect(page.locator("#job-count")).to_have_text("2")
