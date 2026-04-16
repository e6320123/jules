import pytest
from playwright.sync_api import Page, expect

def test_dashboard_initial_render(page: Page):
    page.goto("/")
    expect(page.locator("#job-list li")).to_have_count(3)
    expect(page.locator("#job-count")).to_have_text("3")

def test_add_job(page: Page):
    page.goto("/")
    page.click("#add-job-btn")
    page.fill("#job-title", "測試工程師")
    page.fill("#job-dept", "測試部")
    page.fill("#job-loc", "台中市")
    page.click("#save-job")

    expect(page.locator("#job-list li")).to_have_count(4)
    expect(page.get_by_text("測試工程師")).to_be_visible()
    expect(page.locator("#job-count")).to_have_text("4")

def test_edit_job(page: Page):
    page.goto("/")
    # Click edit on the first job (資深軟體工程師)
    first_job_edit_btn = page.locator(".edit-btn").first
    first_job_edit_btn.click()

    # Check if fields are pre-filled
    expect(page.locator("#job-title")).to_have_value("資深軟體工程師 (Backend)")

    # Update title
    page.fill("#job-title", "資深後端工程師 (Updated)")
    page.click("#save-job")

    expect(page.get_by_text("資深後端工程師 (Updated)")).to_be_visible()
    expect(page.get_by_text("資深軟體工程師 (Backend)")).not_to_be_visible()

def test_search_job(page: Page):
    page.goto("/")
    page.fill("#search-input", "產品")

    # Only "產品經理 (Mobile)" should remain
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.get_by_text("產品經理 (Mobile)")).to_be_visible()
    expect(page.get_by_text("資深軟體工程師")).not_to_be_visible()
    expect(page.locator("#job-count")).to_have_text("1")

    # Clear search
    page.fill("#search-input", "")
    expect(page.locator("#job-list li")).to_have_count(3)

def test_delete_job(page: Page):
    page.goto("/")
    # Set up dialog handler for confirmation
    page.on("dialog", lambda dialog: dialog.accept())

    # Delete the first job
    page.locator(".delete-btn").first.click()

    expect(page.locator("#job-list li")).to_have_count(2)
    expect(page.locator("#job-count")).to_have_text("2")
