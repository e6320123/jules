import pytest
from playwright.sync_api import Page, expect

def test_initial_render(page: Page):
    page.goto("/")
    expect(page.locator("#job-list")).to_be_visible()
    # Check if default jobs are rendered (3 jobs)
    expect(page.locator("#job-list li")).to_have_count(3)
    expect(page.locator("#job-count")).to_have_text("3")

def test_search_filtering(page: Page):
    page.goto("/")
    search_input = page.locator("#search-input")

    # Search by title
    search_input.fill("資深")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師")
    expect(page.locator("#job-count")).to_have_text("1")

    # Search by department
    search_input.fill("產品")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-list")).to_contain_text("產品部")

    # Clear search
    search_input.fill("")
    expect(page.locator("#job-list li")).to_have_count(3)

def test_add_job(page: Page):
    page.goto("/")
    page.click("#add-job-btn")

    expect(page.locator("#modal-title")).to_have_text("新增職缺")

    page.fill("#job-title", "測試職缺")
    page.fill("#job-dept", "測試部")
    page.fill("#job-loc", "測試地點")

    page.click("#save-job")

    expect(page.locator("#job-modal")).to_be_hidden()
    expect(page.locator("#job-list")).to_contain_text("測試職缺")
    expect(page.locator("#job-count")).to_have_text("4")

def test_edit_job(page: Page):
    page.goto("/")
    # Click the first edit button
    page.locator(".edit-btn").first.click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")

    # Check if fields are populated
    expect(page.locator("#job-title")).not_to_have_value("")

    page.fill("#job-title", "更新後的職稱")
    page.click("#save-job")

    expect(page.locator("#job-modal")).to_be_hidden()
    expect(page.locator("#job-list")).to_contain_text("更新後的職稱")

def test_delete_job(page: Page):
    page.goto("/")

    # Handle the confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    # Delete the first job
    page.locator(".delete-btn").first.click()

    expect(page.locator("#job-list li")).to_have_count(2)
    expect(page.locator("#job-count")).to_have_text("2")
