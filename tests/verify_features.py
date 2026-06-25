import re
import pytest
from playwright.sync_api import Page, expect

def test_dashboard_basic_render(page: Page):
    page.goto("/")
    expect(page).to_have_title("職缺管理面板")
    expect(page.locator("nav")).to_contain_text("HR 管理系統")
    expect(page.locator("#job-list li")).to_have_count(3)

def test_add_job(page: Page):
    page.goto("/")
    page.get_by_role("button", name="+ 新增職缺").click()

    expect(page.locator("#modal-title")).to_have_text("新增職缺")

    page.get_by_label("職稱", exact=True).fill("自動化測試工程師")
    page.get_by_label("部門", exact=True).fill("品質保證部")
    page.get_by_label("地點", exact=True).fill("台北市")
    page.get_by_label("職位類型").select_option("全職")
    page.get_by_label("狀態").select_option("徵才中")

    page.get_by_role("button", name="儲存", exact=True).click()

    expect(page.locator("#job-list")).to_contain_text("自動化測試工程師")
    expect(page.locator("#job-count")).to_have_text("4")

def test_edit_job(page: Page):
    page.goto("/")
    # Edit the first job
    first_job = page.locator("#job-list li").first
    first_job.get_by_title("編輯").click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")

    page.get_by_label("職稱", exact=True).fill("已修改的職位名稱")
    page.get_by_role("button", name="儲存", exact=True).click()

    expect(page.locator("#job-list")).to_contain_text("已修改的職位名稱")
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師 (Backend)")

def test_delete_job(page: Page):
    page.goto("/")
    job_to_delete = "產品經理 (Mobile)"
    expect(page.locator("#job-list")).to_contain_text(job_to_delete)

    # Handle confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    # Find the job item and click its delete button
    job_item = page.locator("#job-list li", has_text=job_to_delete)
    job_item.get_by_title("刪除").click()

    expect(page.locator("#job-list")).not_to_contain_text(job_to_delete)
    expect(page.locator("#job-count")).to_have_text("2")

def test_search_job(page: Page):
    page.goto("/")
    search_input = page.get_by_placeholder("搜尋職稱或部門...", exact=True)

    # Search by title
    search_input.fill("UI/UX")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-list")).to_contain_text("UI/UX 設計師")

    # Search by department
    search_input.fill("產品部")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-list")).to_contain_text("產品經理 (Mobile)")

    # Search non-existent
    search_input.fill("不存在的職位")
    expect(page.locator("#job-list li")).to_have_count(0)
    expect(page.locator("#job-count")).to_have_text("0")
