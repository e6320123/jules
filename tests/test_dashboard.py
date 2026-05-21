import pytest
from playwright.sync_api import Page, expect

def test_dashboard_title(page: Page):
    page.goto("/")
    expect(page).to_have_title("職缺管理面板")
    expect(page.locator("h1")).to_have_text("職缺管理面板")

def test_add_job(page: Page):
    page.goto("/")
    initial_count_text = page.locator("#job-count").inner_text()

    # Open modal
    page.click("#add-job-btn")
    expect(page.locator("#job-modal")).to_be_visible()

    # Fill form
    page.fill("#job-title", "測試職位")
    page.fill("#job-dept", "測試部門")
    page.fill("#job-loc", "測試地點")
    page.select_option("#job-status", "徵才中")

    # Save
    page.click("#save-job")

    # Verify modal closed
    expect(page.locator("#job-modal")).to_be_hidden()

    # Verify new job in list
    expect(page.locator("#job-list")).to_contain_text("測試職位")
    expect(page.locator("#job-list")).to_contain_text("測試部門")

    # Verify count updated
    new_count_text = page.locator("#job-count").inner_text()
    assert initial_count_text != new_count_text

def test_search_job(page: Page):
    page.goto("/")
    # Clear local storage and reload to ensure predictable state if needed
    # (Using default jobs: Backend, Mobile, UI/UX)

    page.fill("#search-input", "Backend")
    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師 (Backend)")
    expect(page.locator("#job-list")).not_to_contain_text("產品經理 (Mobile)")

    count_text = page.locator("#job-count").inner_text()
    assert count_text.startswith("1 /")

def test_edit_job(page: Page):
    page.goto("/")

    # Click first edit button
    page.locator(".edit-btn").first.click()
    expect(page.locator("#modal-title")).to_have_text("編輯職缺")

    # Update title
    page.fill("#job-title", "更新後的職位名稱")
    page.click("#save-job")

    # Verify change
    expect(page.locator("#job-list")).to_contain_text("更新後的職位名稱")

def test_delete_job(page: Page):
    page.goto("/")
    initial_count_text = page.locator("#job-count").inner_text()

    # Handle dialog
    page.on("dialog", lambda dialog: dialog.accept())

    # Click first delete button
    page.locator(".delete-btn").first.click()

    # Verify count decreased
    new_count_text = page.locator("#job-count").inner_text()
    # E.g. "2 / 3" -> "2 / 2" (roughly, depending on state)
    assert new_count_text != initial_count_text
