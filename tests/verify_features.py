import pytest
import re
import os
from playwright.sync_api import Page, expect

@pytest.fixture(scope="module", autouse=True)
def setup_verification_dir():
    os.makedirs("/home/jules/verification", exist_ok=True)

def test_dashboard_load(page: Page):
    page.goto("/")
    expect(page).to_have_title("職缺管理面板")
    expect(page.get_by_text("HR 管理系統")).to_be_visible()
    page.screenshot(path="/home/jules/verification/dashboard_load.png")

def test_search_functionality(page: Page):
    page.goto("/")
    # Using get_by_placeholder which is unambiguous
    search_input = page.get_by_placeholder("搜尋職稱或部門...")

    # Search for "資深"
    search_input.fill("資深")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師")
    page.screenshot(path="/home/jules/verification/search_result.png")

    # Search for non-existent
    search_input.fill("不存在的職位")
    expect(page.locator("#job-list li")).to_have_count(0)

def test_add_job(page: Page):
    page.goto("/")
    page.get_by_role("button", name="+ 新增職缺").click()

    # Use exact=True for all fields to avoid conflicts with search input's aria-label
    page.get_by_label("職稱", exact=True).fill("測試職位")
    page.get_by_label("部門", exact=True).fill("測試部")
    page.get_by_label("地點", exact=True).fill("遠端")
    page.get_by_label("職位類型").select_option("實習")
    page.get_by_label("狀態").select_option("徵才中")

    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-list")).to_contain_text("測試職位")
    expect(page.locator("#job-list")).to_contain_text("測試部 · 遠端 · 實習")
    page.screenshot(path="/home/jules/verification/add_job_success.png")

def test_edit_job(page: Page):
    page.goto("/")

    # Edit the first job (資深軟體工程師)
    first_job = page.locator("#job-list li").filter(has_text="資深軟體工程師").first
    first_job.locator(".edit-btn").click()

    page.get_by_label("職稱", exact=True).fill("資深軟體工程師 (已修改)")
    page.get_by_label("狀態").select_option("暫停中")
    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師 (已修改)")
    expect(page.locator("#job-list")).to_contain_text("暫停中")
    page.screenshot(path="/home/jules/verification/edit_job_success.png")

def test_delete_job(page: Page):
    page.goto("/")

    # Get initial count of jobs visible
    initial_count = page.locator("#job-list li").count()

    # Delete a job (the first one)
    page.on("dialog", lambda dialog: dialog.accept())
    page.locator("#job-list li").first.locator(".delete-btn").click()

    # Wait for the count to decrease
    expect(page.locator("#job-list li")).to_have_count(initial_count - 1)
    page.screenshot(path="/home/jules/verification/delete_job_success.png")
