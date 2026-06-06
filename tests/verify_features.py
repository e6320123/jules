import pytest
from playwright.sync_api import Page, expect

def test_add_job(page: Page):
    page.goto("/")

    # Click add button
    page.get_by_role("button", name="+ 新增職缺").click()

    # Fill form
    page.get_by_label("職稱").fill("自動化測試工程師")
    page.get_by_label("部門").fill("QA部")
    page.get_by_label("地點").fill("遠端")

    # Save
    page.get_by_role("button", name="儲存").click()

    # Verify
    expect(page.locator("#job-list")).to_contain_text("自動化測試工程師")
    expect(page.locator("#job-list")).to_contain_text("QA部")

def test_edit_job(page: Page):
    page.goto("/")

    # Find first edit button
    edit_btn = page.locator(".edit-btn").first
    edit_btn.click()

    # Modify fields
    page.get_by_label("職稱").fill("已修改的職稱")
    page.get_by_role("button", name="儲存").click()

    # Verify
    expect(page.locator("#job-list")).to_contain_text("已修改的職稱")

def test_search_job(page: Page):
    page.goto("/")

    # Initial count
    initial_count = page.locator("#job-list li").count()

    # Search
    page.get_by_placeholder("搜尋職稱...").fill("Backend")

    # Verify filtered results
    expect(page.locator("#job-list")).to_contain_text("Backend")
    # Should be only one Backend job by default
    assert page.locator("#job-list li").count() < initial_count

def test_delete_job(page: Page):
    page.goto("/")

    # Handle confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    initial_text = page.locator("#job-list").inner_text()

    # Delete first job
    page.locator(".delete-btn").first.click()

    # Verify it's gone
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師 (Backend)")

def test_validation(page: Page):
    page.goto("/")

    # Handle alert
    page.on("dialog", lambda dialog: dialog.accept())

    # Click add button
    page.get_by_role("button", name="+ 新增職缺").click()

    # Try to save empty form
    page.get_by_role("button", name="儲存").click()

    # Modal should still be visible if validation prevents close
    expect(page.locator("#job-modal")).to_be_visible()
