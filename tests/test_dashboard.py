import pytest
from playwright.sync_api import Page, expect

def test_add_job(page: Page, base_url: str):
    page.goto(base_url)

    # Click add button
    page.click("#add-job-btn")

    # Fill in details
    page.fill("#job-title", "測試工程師")
    page.fill("#job-dept", "測試部")
    page.fill("#job-loc", "台北")

    # Save
    page.click("#save-job")

    # Verify
    expect(page.locator("#job-list")).to_contain_text("測試工程師")
    expect(page.locator("#job-count")).to_have_text("4")

def test_search_job(page: Page, base_url: str):
    page.goto(base_url)

    # Initial count should be 3
    expect(page.locator("#job-count")).to_have_text("3")

    # Search for "資深"
    page.fill("#search-input", "資深")

    # Verify filtered list
    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師")
    expect(page.locator("#job-count")).to_have_text("1")

    # Search for something that doesn't exist
    page.fill("#search-input", "不存在的職缺")
    expect(page.locator("#job-count")).to_have_text("0")

def test_edit_job(page: Page, base_url: str):
    page.goto(base_url)

    # Find the first job (資深軟體工程師) and click Edit
    job_item = page.locator("#job-list li").first
    job_item.get_by_role("button", name="編輯").click()

    # Verify modal is pre-filled
    expect(page.locator("#modal-title")).to_have_text("編輯職缺")
    expect(page.locator("#job-title")).to_have_value("資深軟體工程師 (Backend)")

    # Change title
    page.fill("#job-title", "更新後的工程師")
    page.click("#save-job")

    # Verify update
    expect(page.locator("#job-list")).to_contain_text("更新後的工程師")
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師 (Backend)")

def test_delete_job(page: Page, base_url: str):
    page.goto(base_url)

    # Initial count
    expect(page.locator("#job-count")).to_have_text("3")

    # Handle the confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    # Delete the first job
    job_item = page.locator("#job-list li").first
    job_item.get_by_role("button", name="刪除").click()

    # Verify deletion
    expect(page.locator("#job-count")).to_have_text("2")
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師 (Backend)")
