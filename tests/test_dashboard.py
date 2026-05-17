import pytest
from playwright.sync_api import Page, expect

@pytest.fixture(autouse=True)
def setup(page: Page):
    page.goto("/")
    # Clear localStorage to ensure a clean state if needed,
    # but the app loads defaults if empty.
    page.evaluate("localStorage.clear()")
    page.reload()

def test_dashboard_title(page: Page):
    expect(page).to_have_title("職缺管理面板")
    expect(page.locator("h1")).to_have_text("職缺管理面板")

def test_search_functionality(page: Page):
    # Search for "研發部"
    search_input = page.locator("#search-input")
    search_input.fill("研發部")

    # Check if only one job is visible
    job_items = page.locator("#job-list li")
    expect(job_items).to_have_count(1)
    expect(job_items.first).to_contain_text("研發部")

    # Check job count text
    expect(page.locator("#job-count")).to_have_text("1 / 3")

def test_add_job(page: Page):
    page.click("#add-job-btn")

    page.fill("#job-title", "New QA Engineer")
    page.fill("#job-dept", "QA")
    page.fill("#job-loc", "Taipei")
    page.select_option("#job-status", "徵才中")

    page.click("#save-job")

    # Verify new job appears in the list
    expect(page.locator("#job-list")).to_contain_text("New QA Engineer")
    expect(page.locator("#job-count")).to_have_text("4")

def test_edit_job(page: Page):
    # Edit the first job (資深軟體工程師 (Backend))
    first_job_edit_btn = page.locator(".edit-btn").first
    first_job_edit_btn.click()

    # Check if modal is filled with correct data
    expect(page.locator("#modal-title")).to_have_text("編輯職缺")
    expect(page.locator("#job-title")).to_have_value("資深軟體工程師 (Backend)")

    # Change title and status
    page.fill("#job-title", "Staff Engineer")
    page.select_option("#job-status", "已關閉")

    page.click("#save-job")

    # Verify changes
    expect(page.locator("#job-list")).to_contain_text("Staff Engineer")
    expect(page.locator("#job-list")).to_contain_text("已關閉")

def test_delete_job(page: Page):
    # Setup dialog handler for delete confirmation
    page.on("dialog", lambda dialog: dialog.accept())

    initial_count = page.locator("#job-list li").count()

    # Delete the first job
    page.locator(".delete-btn").first.click()

    # Verify count decreased
    expect(page.locator("#job-list li")).to_have_count(initial_count - 1)
    expect(page.locator("#job-count")).to_have_text(str(initial_count - 1))

def test_modal_reset_on_add(page: Page):
    # First edit a job to fill modal with data
    page.locator(".edit-btn").first.click()
    page.click("#close-modal")

    # Then click add and check if fields are empty
    page.click("#add-job-btn")
    expect(page.locator("#modal-title")).to_have_text("新增職缺")
    expect(page.locator("#job-title")).to_have_value("")
    expect(page.locator("#job-dept")).to_have_value("")
    expect(page.locator("#job-loc")).to_have_value("")
    expect(page.locator("#job-status")).to_have_value("徵才中")
