import pytest
import re
from playwright.sync_api import Page, expect

@pytest.fixture(autouse=True)
def setup(page: Page):
    # Clear localStorage before each test to ensure a clean state
    page.goto("/")
    page.evaluate("localStorage.clear()")
    page.reload()

def test_dashboard_initial_load(page: Page):
    expect(page).to_have_title("職缺管理面板")
    expect(page.get_by_text("HR 管理系統")).to_be_visible()
    # Check default jobs (3 from script)
    expect(page.locator("#job-list li")).to_have_count(3)
    expect(page.locator("#job-count")).to_have_text("3")

def test_add_job(page: Page):
    page.get_by_role("button", name="+ 新增職缺").click()

    # Verify modal is visible
    expect(page.locator("#job-modal")).to_be_visible()
    expect(page.locator("#modal-title")).to_have_text("新增職缺")

    # Fill form
    page.get_by_label("職稱", exact=True).fill("測試工程師")
    page.get_by_label("部門", exact=True).fill("QA部")
    page.get_by_label("地點", exact=True).fill("新竹市")
    page.get_by_label("職位類型", exact=True).select_option("實習")
    page.get_by_label("狀態", exact=True).select_option("徵才中")

    page.get_by_role("button", name="儲存").click()

    # Verify modal is hidden
    expect(page.locator("#job-modal")).to_be_hidden()

    # Verify new job appears
    expect(page.locator("#job-list")).to_contain_text("測試工程師")
    expect(page.locator("#job-list")).to_contain_text("QA部 · 新竹市 · 實習")
    expect(page.locator("#job-count")).to_have_text("4")

def test_edit_job(page: Page):
    # Edit the first job (資深軟體工程師)
    first_job = page.locator("#job-list li").first
    first_job.get_by_role("button", name="編輯").click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")
    expect(page.get_by_label("職稱", exact=True)).to_have_value("資深軟體工程師 (Backend)")

    # Modify values
    page.get_by_label("職稱", exact=True).fill("資深後端架構師")
    page.get_by_label("狀態", exact=True).select_option("已結束")

    page.get_by_role("button", name="儲存").click()

    # Verify updates
    expect(page.locator("#job-list")).to_contain_text("資深後端架構師")
    expect(page.locator("#job-list")).to_contain_text("已結束")

    # Verify status badge color (red for '已結束')
    status_badge = page.locator("#job-list li", has_text="資深後端架構師").locator("span")
    expect(status_badge).to_have_class(re.compile(r".*bg-red-100.*"))

def test_search_jobs(page: Page):
    search_input = page.get_by_placeholder("搜尋職稱或部門...")

    # Search for "產品"
    search_input.fill("產品")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-list")).to_contain_text("產品經理")
    expect(page.locator("#job-count")).to_have_text("1")

    # Search for something non-existent
    search_input.fill("不存在的職缺")
    expect(page.locator("#job-list li")).to_have_count(0)
    expect(page.locator("#job-count")).to_have_text("0")

def test_delete_job(page: Page):
    # Handle confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    initial_count = page.locator("#job-list li").count()

    # Delete the first item
    page.locator("#job-list li").first.get_by_role("button", name="刪除").click()

    # Verify count decreased
    expect(page.locator("#job-list li")).to_have_count(initial_count - 1)
    expect(page.locator("#job-count")).to_have_text(str(initial_count - 1))
