import pytest
from playwright.sync_api import expect

@pytest.fixture(scope="function", autouse=True)
def setup_local_storage(page):
    # Go to the page first to have the correct context for localStorage
    page.goto("/")
    page.evaluate("localStorage.clear()")
    page.reload()

def test_dashboard_initial_state(page):
    page.goto("/")
    # Check if default jobs are rendered (there are 3 default jobs)
    expect(page.locator("#job-count")).to_have_text("3")
    expect(page.locator("#job-list li")).to_have_count(3)

def test_add_new_job(page):
    page.goto("/")
    page.click("#add-job-btn")

    page.fill("#job-title", "測試工程師")
    page.fill("#job-dept", "QA部")
    page.fill("#job-loc", "遠端")
    page.select_option("#job-status", "徵才中")

    page.click("#save-job")

    expect(page.locator("#job-count")).to_have_text("4")
    expect(page.locator("#job-list")).to_contain_text("測試工程師")
    expect(page.locator("#job-list")).to_contain_text("QA部")

def test_edit_job(page):
    page.goto("/")
    # Click the first edit button
    page.locator(".edit-btn").first.click()

    # Update values
    page.fill("#job-title", "已修改職稱")
    page.select_option("#job-status", "已關閉")

    page.click("#save-job")

    expect(page.locator("#job-list")).to_contain_text("已修改職稱")
    # Be specific to avoid multiple matches with the modal select options
    expect(page.locator("#job-list").get_by_text("已關閉")).to_be_visible()

def test_search_job(page):
    page.goto("/")
    # Default list contains '資深軟體工程師 (Backend)'
    page.fill("#search-input", "Backend")

    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師 (Backend)")

    # Search for something non-existent
    page.fill("#search-input", "NonExistentJob")
    expect(page.locator("#job-list li")).to_have_count(0)
    expect(page.locator("#job-count")).to_have_text("0")

def test_delete_job(page):
    page.goto("/")
    initial_count = 3

    # Handle the confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    # Delete the first job
    page.locator(".delete-btn").first.click()

    expect(page.locator("#job-list li")).to_have_count(initial_count - 1)
    expect(page.locator("#job-count")).to_have_text(str(initial_count - 1))
