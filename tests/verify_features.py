import pytest
from playwright.sync_api import Page, expect

def test_search_functionality(page: Page):
    page.goto("/")

    # Check if default jobs are present
    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師")
    expect(page.locator("#job-list")).to_contain_text("產品經理")

    # Perform search
    search_input = page.get_by_label("搜尋職缺")
    search_input.fill("資深")

    # Verify filtering
    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師")
    expect(page.locator("#job-list")).not_to_contain_text("產品經理")

    # Clear search
    search_input.fill("")
    expect(page.locator("#job-list")).to_contain_text("產品經理")

def test_edit_functionality(page: Page):
    page.goto("/")

    # Click edit on the first job
    first_job = page.locator("#job-list li").first
    first_job.get_by_role("button", name="編輯").click()

    # Modify title
    page.get_by_label("職稱").fill("超級工程師")
    page.get_by_role("button", name="儲存").click()

    # Verify update
    expect(page.locator("#job-list")).to_contain_text("超級工程師")
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師 (Backend)")

def test_delete_confirmation(page: Page):
    page.goto("/")

    # Initially 3 jobs
    expect(page.locator("#job-count")).to_have_text("3")

    # Click delete and cancel
    page.once("dialog", lambda dialog: dialog.dismiss())
    page.locator("#job-list li").first.get_by_role("button", name="刪除").click()

    # Should still be 3
    expect(page.locator("#job-count")).to_have_text("3")

    # Click delete and accept
    page.once("dialog", lambda dialog: dialog.accept())
    page.locator("#job-list li").first.get_by_role("button", name="刪除").click()

    # Should be 2
    expect(page.locator("#job-count")).to_have_text("2")
