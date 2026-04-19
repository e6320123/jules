import pytest
import re
from playwright.sync_api import Page, expect

@pytest.fixture(autouse=True)
def setup(page: Page):
    # Ensure localStorage is clean for each test
    page.goto("/")
    page.evaluate("localStorage.clear()")
    page.reload()

def test_initial_load(page: Page):
    expect(page.locator("h1")).to_contain_text("職缺管理面板")
    # Check default jobs are rendered
    expect(page.locator("#job-list li")).to_have_count(3)
    expect(page.locator("#job-count")).to_have_text("3")

def test_add_job(page: Page):
    page.click("#add-job-btn")
    expect(page.locator("#job-modal")).to_be_visible()

    page.fill("#job-title", "測試工程師")
    page.fill("#job-dept", "QA部")
    page.fill("#job-loc", "遠端")
    page.click("#save-job")

    expect(page.locator("#job-modal")).to_be_hidden()
    expect(page.locator("#job-list li")).to_have_count(4)
    expect(page.locator("#job-list")).to_contain_text("測試工程師")
    expect(page.locator("#job-count")).to_have_text("4")

def test_search_job(page: Page):
    # Search for "Backend"
    page.fill("#search-input", "Backend")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師 (Backend)")

    # Search for "研發部"
    page.fill("#search-input", "研發部")
    expect(page.locator("#job-list li")).to_have_count(1)

    # Search for non-existent
    page.fill("#search-input", "不存在的職缺")
    expect(page.locator("#job-list li")).to_have_count(0)
    expect(page.locator("#job-count")).to_have_text("0")

def test_edit_job(page: Page):
    # Click edit on the first job (ID 1: Backend)
    first_job_edit_btn = page.locator("#job-list .edit-btn").first
    first_job_edit_btn.click()

    expect(page.locator("#job-modal")).to_be_visible()
    expect(page.locator("#modal-title")).to_have_text("編輯職缺")

    # Change title
    page.fill("#job-title", "資深後端工程師")
    page.click("#save-job")

    expect(page.locator("#job-modal")).to_be_hidden()
    expect(page.locator("#job-list")).to_contain_text("資深後端工程師")
    expect(page.locator("#job-list")).not_to_contain_text("(Backend)")

def test_delete_job(page: Page):
    # Handle the dialog
    page.on("dialog", lambda dialog: dialog.accept())

    initial_count = 3
    expect(page.locator("#job-list li")).to_have_count(initial_count)

    # Click delete on the first job
    page.locator("#job-list .delete-btn").first.click()

    expect(page.locator("#job-list li")).to_have_count(initial_count - 1)
    expect(page.locator("#job-count")).to_have_text(str(initial_count - 1))
