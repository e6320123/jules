import pytest
from playwright.sync_api import Page, expect

@pytest.fixture(scope="function", autouse=True)
def setup(page: Page):
    # Navigate to the local server
    page.goto("http://localhost:3000")
    # Wait for the job list to be rendered
    page.wait_for_selector("#job-list")

def test_initial_load(page: Page):
    """Verify that default jobs are loaded."""
    job_items = page.locator("#job-list li")
    expect(job_items).to_have_count(3)
    expect(page.locator("#job-count")).to_have_text("3")

def test_add_job(page: Page):
    """Verify that a new job can be added."""
    page.click("#add-job-btn")
    page.fill("#job-title", "測試職缺")
    page.fill("#job-dept", "測試部")
    page.fill("#job-loc", "遠端")
    page.click("#save-job")

    # Verify new job appears in the list
    expect(page.locator("#job-list")).to_contain_text("測試職缺")
    expect(page.locator("#job-count")).to_have_text("4")

def test_delete_job(page: Page):
    """Verify that a job can be deleted."""
    # Delete the first job
    initial_count = 3
    first_delete_btn = page.locator(".delete-btn").first
    first_delete_btn.click()

    # Verify job is removed
    job_items = page.locator("#job-list li")
    expect(job_items).to_have_count(initial_count - 1)
    expect(page.locator("#job-count")).to_have_text(str(initial_count - 1))

def test_edit_job(page: Page):
    """Verify that a job can be edited."""
    # Edit the first job
    first_job_item = page.locator("#job-list li").first
    original_title = first_job_item.locator(".text-lg").text_content()

    first_edit_btn = page.locator(".edit-btn").first
    first_edit_btn.click()

    # Check if modal title changed
    expect(page.locator("#modal-title")).to_have_text("編輯職缺")

    # Update title
    new_title = original_title + " (已更新)"
    page.fill("#job-title", new_title)
    page.click("#save-job")

    # Verify changes in the list
    expect(first_job_item).to_contain_text(new_title)
    # Date should also be updated to today
    today = page.evaluate("new Date().toISOString().split('T')[0]")
    expect(first_job_item).to_contain_text(f"更新於 {today}")
