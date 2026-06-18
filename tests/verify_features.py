import pytest
from playwright.sync_api import Page, expect
import time

def test_add_job(page: Page):
    page.goto("/")

    # Click Add Job button
    page.click("#add-job-btn")

    # Fill in the form
    page.fill("#job-title", "Test Job Title")
    page.fill("#job-dept", "Test Department")
    page.fill("#job-loc", "Test Location")
    page.select_option("#job-type", "兼職")
    page.select_option("#job-status", "徵才中")

    # Save the job
    page.click("#save-job")

    # Verify the job is in the list
    expect(page.locator("#job-list")).to_contain_text("Test Job Title")
    expect(page.locator("#job-list")).to_contain_text("Test Department")

def test_edit_job(page: Page):
    page.goto("/")

    # Click Edit on the first job (default job 1)
    first_job_edit_btn = page.locator(".edit-btn").first
    first_job_edit_btn.click()

    # Verify modal opens with correct title
    expect(page.locator("#modal-title")).to_have_text("編輯職缺")

    # Modify title
    page.fill("#job-title", "Updated Job Title")
    page.click("#save-job")

    # Verify update
    expect(page.locator("#job-list")).to_contain_text("Updated Job Title")

def test_delete_job(page: Page):
    page.goto("/")

    # Get initial count
    initial_count_text = page.locator("#job-count").inner_text()
    initial_count = int(initial_count_text)

    # Handle confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    # Click Delete on the first job
    page.locator(".delete-btn").first.click()

    # Verify count decreased
    expect(page.locator("#job-count")).to_have_text(str(initial_count - 1))

def test_search_and_filter(page: Page):
    page.goto("/")

    # Search for a specific job
    page.fill("#search-input", "UI/UX")

    # Verify only matches are shown
    expect(page.locator("#job-list")).to_contain_text("UI/UX 設計師")
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師")

    # Reset search and use status filter
    page.fill("#search-input", "")
    page.select_option("#filter-status", "暫停中")

    # Verify status filter
    expect(page.locator("#job-list")).to_contain_text("產品經理")
    expect(page.locator("#job-list")).not_to_contain_text("UI/UX 設計師")
