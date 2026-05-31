import pytest
from playwright.sync_api import expect

@pytest.fixture(autouse=True)
def setup(page):
    # Ensure local storage is clear or set to a known state if needed
    page.goto("/")
    page.evaluate("localStorage.clear()")
    page.reload()

def test_add_job(page):
    page.goto("/")
    page.get_by_role("button", name="+ 新增職缺").click()

    page.get_by_label("職稱").fill("測試工程師")
    page.get_by_label("部門").fill("QA部")
    page.get_by_label("地點").fill("台中市")

    page.get_by_role("button", name="儲存", exact=True).click()

    expect(page.get_by_text("測試工程師")).to_be_visible()
    expect(page.get_by_text("QA部 · 台中市")).to_be_visible()
    expect(page.locator("#job-count")).to_contain_text("4") # Default 3 + 1 new

def test_search_job(page):
    page.goto("/")
    # Initial state has '資深軟體工程師', '產品經理', 'UI/UX 設計師'
    search_input = page.get_by_label("搜尋職缺")
    search_input.fill("產品")

    expect(page.get_by_text("產品經理")).to_be_visible()
    expect(page.get_by_text("資深軟體工程師")).not_to_be_visible()
    expect(page.locator("#job-count")).to_contain_text("1")

def test_edit_job(page):
    page.goto("/")
    # Edit the first job '資深軟體工程師'
    page.locator("#job-list").get_by_role("button", name="編輯").first.click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")
    page.get_by_label("職稱").fill("超級工程師")
    page.get_by_role("button", name="儲存").click()

    expect(page.get_by_text("超級工程師")).to_be_visible()
    expect(page.get_by_text("資深軟體工程師")).not_to_be_visible()

def test_delete_job(page):
    page.goto("/")
    # Handle the confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    # Delete 'UI/UX 設計師' (the 3rd one)
    page.locator("#job-list").get_by_role("button", name="刪除").nth(2).click()

    expect(page.get_by_text("UI/UX 設計師")).not_to_be_visible()
    expect(page.locator("#job-count")).to_contain_text("2")
