import pytest
from playwright.sync_api import Page, expect

@pytest.fixture(autouse=True)
def setup(page: Page, base_url: str):
    page.goto(base_url)
    # Clear localStorage to start with a clean state
    page.evaluate("localStorage.clear()")
    page.reload()

def test_add_job(page: Page):
    page.click("#add-job-btn")
    page.fill("#job-title", "測試職缺")
    page.fill("#job-dept", "測試部門")
    page.fill("#job-loc", "測試地點")
    page.click("#save-job")

    expect(page.locator("#job-list")).to_contain_text("測試職缺")
    expect(page.locator("#job-list")).to_contain_text("測試部門")
    expect(page.locator("#job-count")).to_have_text("4") # Default 3 + 1

def test_edit_job(page: Page):
    # Edit the first default job (id: 1, title: 資深軟體工程師 (Backend))
    page.locator("#job-list li").filter(has_text="資深軟體工程師 (Backend)").locator("button.edit-btn").click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")
    page.fill("#job-title", "資深軟體工程師 (Edited)")
    page.click("#save-job")

    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師 (Edited)")
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師 (Backend)")

def test_delete_job(page: Page):
    # Handle the confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    initial_count = page.locator("#job-list li").count()
    page.locator("#job-list li").first.locator("button.delete-btn").click()

    expect(page.locator("#job-list li")).to_have_count(initial_count - 1)
    expect(page.locator("#job-count")).to_have_text(str(initial_count - 1))

def test_search_job(page: Page):
    page.fill("#search-input", "產品部")

    # Only "產品經理 (Mobile)" should be visible
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-list")).to_contain_text("產品部")
    expect(page.locator("#job-list")).not_to_contain_text("研發部")

    page.fill("#search-input", "")
    expect(page.locator("#job-list li")).to_have_count(3)
