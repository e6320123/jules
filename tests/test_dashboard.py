import pytest
from playwright.sync_api import Page, expect

@pytest.fixture(scope="function", autouse=True)
def setup_storage(page: Page, base_url: str):
    page.goto(base_url)
    # Clear localStorage to ensure a clean state
    page.evaluate("localStorage.clear()")
    page.reload()

def test_initial_render(page: Page, base_url: str):
    page.goto(base_url)
    # Check for default jobs
    expect(page.get_by_text("資深軟體工程師 (Backend)")).to_be_visible()
    expect(page.get_by_text("產品經理 (Mobile)")).to_be_visible()
    expect(page.get_by_text("UI/UX 設計師")).to_be_visible()
    expect(page.locator("#job-count")).to_have_text("3")

def test_add_job(page: Page, base_url: str):
    page.goto(base_url)
    page.click("#add-job-btn")

    page.fill("#job-title", "測試職缺")
    page.fill("#job-dept", "測試部")
    page.fill("#job-loc", "遠端")
    page.select_option("#job-status", "徵才中")

    page.click("#save-job")

    expect(page.get_by_text("測試職缺")).to_be_visible()
    expect(page.get_by_text("測試部")).to_be_visible()
    expect(page.locator("#job-count")).to_have_text("4")

def test_edit_job(page: Page, base_url: str):
    page.goto(base_url)
    # Click edit on the first job (資深軟體工程師)
    page.locator(".edit-btn").first.click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")
    page.fill("#job-title", "資深軟體工程師 (Updated)")
    page.select_option("#job-status", "暫停中")

    page.click("#save-job")

    expect(page.get_by_text("資深軟體工程師 (Updated)")).to_be_visible()
    # Check only within the job list to avoid counting the modal select option
    expect(page.locator("#job-list").get_by_text("暫停中")).to_have_count(2)

def test_delete_job(page: Page, base_url: str):
    page.goto(base_url)

    # Handle the dialog
    page.on("dialog", lambda dialog: dialog.accept())

    # Delete the first job
    page.locator(".delete-btn").first.click()

    expect(page.get_by_text("資深軟體工程師 (Backend)")).not_to_be_visible()
    expect(page.locator("#job-count")).to_have_text("2")

def test_search_filter(page: Page, base_url: str):
    page.goto(base_url)

    # Search for "產品"
    page.fill("#search-input", "產品")

    expect(page.get_by_text("產品經理 (Mobile)")).to_be_visible()
    expect(page.get_by_text("資深軟體工程師 (Backend)")).not_to_be_visible()
    expect(page.get_by_text("UI/UX 設計師")).not_to_be_visible()
    expect(page.locator("#job-count")).to_have_text("1")

    # Clear search
    page.fill("#search-input", "")
    expect(page.locator("#job-count")).to_have_text("3")
