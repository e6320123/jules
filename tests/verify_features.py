import pytest
from playwright.sync_api import Page, expect
import re

def test_search_functionality(page: Page):
    page.goto("/")

    # Wait for the job list to load
    page.wait_for_selector("#job-list li")

    # Count initial jobs
    initial_count = page.locator("#job-list li").count()
    assert initial_count >= 3

    # Search for 'Backend'
    search_input = page.locator("#search-input")
    search_input.fill("Backend")

    # Expect only 1 job to match 'Backend' based on DEFAULT_JOBS
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-list li").first).to_contain_text("Backend")

def test_add_and_edit_job(page: Page):
    page.goto("/")

    # Add a new job
    page.click("#add-job-btn")
    page.fill("#job-title", "Test Engineer")
    page.fill("#job-dept", "QA")
    page.fill("#job-loc", "Taipei")
    page.click("#save-job")

    # Verify job added
    expect(page.locator("#job-list")).to_contain_text("Test Engineer")

    # Edit the job
    # Find the edit button for 'Test Engineer'
    job_item = page.locator("#job-list li", has_text="Test Engineer")
    job_item.locator(".edit-btn").click()

    # Verify modal title and current values
    expect(page.locator("#modal-title")).to_have_text("編輯職缺")
    expect(page.locator("#job-title")).to_have_value("Test Engineer")

    # Update title
    page.fill("#job-title", "Senior Test Engineer")
    page.click("#save-job")

    # Verify update
    expect(page.locator("#job-list")).to_contain_text("Senior Test Engineer")
    # Use regex to ensure "Test Engineer" is not there as a standalone title
    # Since "Senior Test Engineer" contains "Test Engineer", we check for the absence of the exact previous string
    expect(page.locator("#job-list p.text-lg", has_text=re.compile(r"^Test Engineer$"))).to_have_count(0)

def test_delete_job_with_confirmation(page: Page):
    page.goto("/")

    # Handle the confirm dialog
    page.on("dialog", lambda dialog: dialog.accept())

    # Add a job to delete
    page.click("#add-job-btn")
    page.fill("#job-title", "Delete Me")
    page.fill("#job-dept", "Trash")
    page.fill("#job-loc", "Nowhere")
    page.click("#save-job")

    expect(page.locator("#job-list")).to_contain_text("Delete Me")

    # Delete the job
    job_item = page.locator("#job-list li", has_text="Delete Me")
    job_item.locator(".delete-btn").click()

    # Verify job is gone
    expect(page.locator("#job-list")).not_to_contain_text("Delete Me")
