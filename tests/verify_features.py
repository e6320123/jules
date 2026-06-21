import pytest
from playwright.sync_api import Page, expect
import time

def test_add_job(page: Page):
    page.goto("/")

    # Click add button
    page.click("#add-job-btn")

    # Fill in details
    page.fill("#job-title", "測試職缺")
    page.fill("#job-dept", "QA部")
    page.fill("#job-loc", "遠端")
    page.select_option("#job-type", "約聘")
    page.select_option("#job-status", "徵才中")

    # Save
    page.click("#save-job")

    # Verify in list
    expect(page.locator("#job-list")).to_contain_text("測試職缺")
    expect(page.locator("#job-list")).to_contain_text("QA部")
    expect(page.locator("#job-count")).to_have_text("4") # 3 default + 1 new

def test_search_and_filter(page: Page):
    page.goto("/")

    # Search for 'Backend'
    page.fill("#search-input", "Backend")
    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師 (Backend)")
    expect(page.locator("#job-list")).not_to_contain_text("產品經理 (Mobile)")
    expect(page.locator("#job-count")).to_have_text("1")

    # Clear search and filter by status
    page.fill("#search-input", "")
    page.select_option("#status-filter", "暫停中")
    expect(page.locator("#job-list")).to_contain_text("產品經理 (Mobile)")
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師 (Backend)")
    expect(page.locator("#job-count")).to_have_text("1")

def test_edit_job(page: Page):
    page.goto("/")

    # Find edit button for first job
    first_job_item = page.locator("#job-list li").first
    first_job_item.locator(".edit-btn").click()

    # Update title
    page.fill("#job-title", "已修改的職稱")
    page.select_option("#job-status", "已結束")
    page.click("#save-job")

    # Verify update
    expect(page.locator("#job-list")).to_contain_text("已修改的職稱")
    expect(page.locator("#job-list")).to_contain_text("已結束")

def test_delete_job(page: Page):
    page.goto("/")

    # Handle dialog
    page.on("dialog", lambda dialog: dialog.accept())

    # Click delete on the first item
    initial_count = int(page.inner_text("#job-count"))
    page.locator("#job-list li").first.locator(".delete-btn").click()

    # Verify count decreased
    expect(page.locator("#job-count")).to_have_text(str(initial_count - 1))

def test_persistence(page: Page):
    page.goto("/")

    # Add a unique job
    unique_title = f"Unique Job {int(time.time())}"
    page.click("#add-job-btn")
    page.fill("#job-title", unique_title)
    page.fill("#job-dept", "Persistence Test")
    page.fill("#job-loc", "Storage")
    page.click("#save-job")

    # Reload page
    page.reload()

    # Verify it's still there
    expect(page.locator("#job-list")).to_contain_text(unique_title)
