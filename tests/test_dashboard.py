import pytest
from playwright.sync_api import expect

@pytest.fixture(autouse=True)
def setup(page):
    # Clear localStorage before each test
    page.goto("/")
    page.evaluate("localStorage.clear()")
    page.reload()

def test_add_job(page):
    page.goto("/")
    page.click("#add-job-btn")

    page.get_by_label("職稱", exact=True).fill("測試職缺")
    page.get_by_label("部門", exact=True).fill("測試部門")
    page.get_by_label("地點", exact=True).fill("測試地點")

    page.click("#save-job")

    expect(page.locator("#job-list")).to_contain_text("測試職缺")
    expect(page.locator("#job-list")).to_contain_text("測試部門")
    expect(page.locator("#job-list")).to_contain_text("測試地點")
    expect(page.locator("#job-count")).to_have_text("4")

def test_edit_job(page):
    page.goto("/")
    # Click edit on the first job (資深軟體工程師)
    page.locator("#job-list >> text=編輯").first.click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")

    page.get_by_label("職稱", exact=True).fill("已編輯職稱")
    page.select_option("#job-status", "已關閉")

    page.click("#save-job")

    expect(page.locator("#job-list")).to_contain_text("已編輯職稱")
    expect(page.locator("#job-list")).to_contain_text("已關閉")

def test_delete_job(page):
    page.goto("/")
    initial_count = page.locator(".delete-btn").count()

    # Handle the confirm dialog
    page.on("dialog", lambda dialog: dialog.accept())

    page.locator(".delete-btn").first.click()

    expect(page.locator(".delete-btn")).to_have_count(initial_count - 1)
    expect(page.locator("#job-count")).to_have_text(str(initial_count - 1))

def test_search_job(page):
    page.goto("/")

    # Search for "Backend"
    page.fill("#search-input", "Backend")

    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師 (Backend)")
    expect(page.locator("#job-list")).not_to_contain_text("產品經理 (Mobile)")
    expect(page.locator("#job-count")).to_have_text("1 / 3")

    # Search for non-existent job
    page.fill("#search-input", "NonExistentJob")
    expect(page.locator("#job-list")).to_be_empty()
    expect(page.locator("#job-count")).to_have_text("0 / 3")
