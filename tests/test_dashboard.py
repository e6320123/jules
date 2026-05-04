import pytest
from playwright.sync_api import Page, expect

def test_dashboard_title(page: Page):
    page.goto("/")
    expect(page).to_have_title("職缺管理面板")

def test_add_job(page: Page):
    page.goto("/")
    page.click("#add-job-btn")

    # Fill in the form
    page.fill("#job-title", "測試工程師")
    page.fill("#job-dept", "QA部")
    page.fill("#job-loc", "遠端")

    page.click("#save-job")

    # Verify the new job appears in the list
    expect(page.locator("#job-list")).to_contain_text("測試工程師")
    expect(page.locator("#job-list")).to_contain_text("QA部")

def test_search_job(page: Page):
    page.goto("/")
    # Initial count check
    initial_count = page.locator(".edit-btn").count()

    # Search for something specific
    page.fill("#search-input", "UI/UX")

    # Verify filtering
    expect(page.locator("#job-list")).to_contain_text("UI/UX")
    # Should only have 1 item if it's the default jobs
    expect(page.locator(".edit-btn")).to_have_count(1)

    # Clear search
    page.fill("#search-input", "")
    expect(page.locator(".edit-btn")).to_have_count(initial_count)

def test_edit_job(page: Page):
    page.goto("/")

    # Find the first job and edit it
    first_job_title = page.locator("#job-list li p").first.inner_text()
    page.locator(".edit-btn").first.click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")

    new_title = f"已編輯: {first_job_title}"
    page.fill("#job-title", new_title)
    page.click("#save-job")

    expect(page.locator("#job-list")).to_contain_text(new_title)

def test_delete_job(page: Page):
    page.goto("/")

    # Handle the confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    initial_count = page.locator(".edit-btn").count()
    if initial_count > 0:
        page.locator(".delete-btn").first.click()
        expect(page.locator(".edit-btn")).to_have_count(initial_count - 1)
