import pytest
import re
from playwright.sync_api import Page, expect

def test_dashboard_title(page: Page):
    page.goto("/")
    expect(page).to_have_title("職缺管理面板")
    expect(page.locator("nav")).to_contain_text("HR 管理系統")

def test_add_job(page: Page):
    page.goto("/")
    page.get_by_role("button", name="+ 新增職缺").click()

    expect(page.locator("#modal-title")).to_have_text("新增職缺")

    page.get_by_label("職稱", exact=True).fill("自動化測試工程師")
    page.get_by_label("部門").fill("QA部")
    page.get_by_label("地點").fill("台北市")
    page.get_by_label("職位類型").select_option("全職")
    page.get_by_label("狀態").select_option("徵才中")

    page.get_by_role("button", name="儲存", exact=True).click()

    # Verify the new job is in the list
    expect(page.locator("#job-list")).to_contain_text("自動化測試工程師")
    expect(page.locator("#job-list")).to_contain_text("QA部")

def test_search_job(page: Page):
    page.goto("/")
    # Initial jobs include "UI/UX 設計師"
    search_input = page.get_by_placeholder("搜尋職稱...")
    search_input.fill("UI/UX")

    expect(page.locator("#job-list")).to_contain_text("UI/UX 設計師")
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師")

    search_input.fill("不存在的職位")
    expect(page.locator("#job-list")).to_be_empty()

def test_edit_job(page: Page):
    page.goto("/")

    # Find the edit button for "產品經理 (Mobile)"
    job_item = page.locator("#job-list li", has_text="產品經理 (Mobile)")
    job_item.get_by_role("button", name="編輯").click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")

    page.get_by_label("職稱", exact=True).fill("產品經理 (iOS)")
    page.get_by_label("狀態").select_option("已結束")

    page.get_by_role("button", name="儲存", exact=True).click()

    # Verify updates
    expect(page.locator("#job-list")).to_contain_text("產品經理 (iOS)")
    expect(page.locator("#job-list")).not_to_contain_text("產品經理 (Mobile)")

    # Verify status badge color change (已結束 is red)
    status_badge = page.locator("#job-list li", has_text="產品經理 (iOS)").locator("span")
    expect(status_badge).to_have_class(re.compile(r"bg-red-100"))

def test_delete_job(page: Page):
    page.goto("/")

    # Setup dialog handler
    page.on("dialog", lambda dialog: dialog.accept())

    job_count_before = page.locator("#job-count").inner_text()

    # Delete "資深軟體工程師 (Backend)"
    job_item = page.locator("#job-list li", has_text="資深軟體工程師 (Backend)")
    job_item.get_by_role("button", name="刪除").click()

    # Verify job is removed
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師 (Backend)")

    job_count_after = page.locator("#job-count").inner_text()
    assert int(job_count_after) == int(job_count_before) - 1
