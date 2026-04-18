import pytest
from playwright.sync_api import Page, expect

@pytest.fixture(scope="function", autouse=True)
def setup(page: Page, base_url: str):
    page.goto(base_url)

def test_add_job(page: Page):
    page.click("#add-job-btn")
    page.fill("#job-title", "測試工程師")
    page.fill("#job-dept", "測試部")
    page.fill("#job-loc", "台北市")
    page.click("#save-job")

    expect(page.locator("#job-list")).to_contain_text("測試工程師")
    expect(page.locator("#job-count")).to_have_text("4")

def test_search_job(page: Page):
    page.fill("#search-input", "研發部")
    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師")
    expect(page.locator("#job-list")).not_to_contain_text("產品經理")
    expect(page.locator("#job-count")).to_have_text("1")

def test_edit_job(page: Page):
    # Edit the first job (資深軟體工程師)
    first_job_edit_btn = page.locator(".edit-btn").first
    first_job_edit_btn.click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")
    page.fill("#job-title", "資深架構師")
    page.click("#save-job")

    expect(page.locator("#job-list")).to_contain_text("資深架構師")
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師")

def test_delete_job(page: Page):
    # Ensure there are 3 jobs initially
    expect(page.locator("#job-count")).to_have_text("3")

    # Handle the confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    # Delete the first job
    page.locator(".delete-btn").first.click()

    expect(page.locator("#job-count")).to_have_text("2")
