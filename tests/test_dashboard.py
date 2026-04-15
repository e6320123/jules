import pytest
from playwright.sync_api import Page, expect

@pytest.fixture(autouse=True)
def setup(page: Page):
    # Clear localStorage before each test
    page.goto("/")
    page.evaluate("localStorage.clear()")
    page.reload()

def test_initial_load(page: Page):
    page.goto("/")
    expect(page.get_by_text("職缺管理面板")).to_be_visible()
    # Check default jobs (3 jobs)
    expect(page.locator("#job-list li")).to_have_count(3)

def test_search_functionality(page: Page):
    page.goto("/")
    search_input = page.get_by_label("搜尋職缺")

    # Search for "Backend"
    search_input.fill("Backend")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.get_by_text("資深軟體工程師 (Backend)")).to_be_visible()

    # Search for "研發部"
    search_input.fill("研發部")
    expect(page.locator("#job-list li")).to_have_count(1)

    # Search for something non-existent
    search_input.fill("NonExistent")
    expect(page.locator("#job-list li")).to_have_count(0)

def test_add_job(page: Page):
    page.goto("/")
    page.get_by_role("button", name="+ 新增職缺").click()

    page.get_by_label("職稱").fill("QA Engineer")
    page.get_by_label("部門").fill("測試部")
    page.get_by_label("地點").fill("台北市")
    page.get_by_label("狀態").select_option("徵才中")

    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-list li")).to_have_count(4)
    expect(page.get_by_text("QA Engineer")).to_be_visible()

def test_edit_job(page: Page):
    page.goto("/")
    # Click edit on the first job
    first_job = page.locator("#job-list li").first
    first_job.get_by_role("button", name="編輯").click()

    expect(page.get_by_text("編輯職缺")).to_be_visible()
    page.get_by_label("職稱").fill("Updated Title")
    page.get_by_label("狀態").select_option("已關閉")

    page.get_by_role("button", name="儲存").click()

    expect(page.get_by_text("Updated Title")).to_be_visible()
    expect(page.locator("#job-list").get_by_text("已關閉")).to_be_visible()

def test_delete_job_with_confirmation(page: Page):
    page.goto("/")

    # Handler for the confirmation dialog
    def handle_dialog(dialog):
        dialog.accept()

    page.on("dialog", handle_dialog)

    # Delete the first job
    first_job = page.locator("#job-list li").first
    first_job.get_by_role("button", name="刪除").click()

    expect(page.locator("#job-list li")).to_have_count(2)
