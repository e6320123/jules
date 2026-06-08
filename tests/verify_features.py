import pytest
import re
from playwright.sync_api import Page, expect

@pytest.fixture(scope="function", autouse=True)
def before_each(page: Page):
    # Clear localStorage to ensure a clean state
    page.goto("/")
    page.evaluate("localStorage.clear()")
    page.reload()

def test_add_job(page: Page):
    page.goto("/")
    page.get_by_role("button", name="+ 新增職缺").click()
    page.get_by_placeholder("職稱", exact=True).fill("QA 工程師")
    page.get_by_placeholder("部門").fill("測試部")
    page.get_by_placeholder("地點").fill("台北市")
    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-list")).to_contain_text("QA 工程師")
    expect(page.locator("#job-count")).to_have_text("4") # Default 3 + 1

def test_edit_job(page: Page):
    page.goto("/")
    # Edit the first default job (資深軟體工程師 (Backend))
    job_item = page.locator("li").filter(has_text="資深軟體工程師 (Backend)")
    job_item.get_by_role("button", name="編輯").click()

    page.get_by_placeholder("職稱", exact=True).fill("資深後端工程師")
    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-list")).to_contain_text("資深後端工程師")
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師 (Backend)")

def test_delete_job(page: Page):
    page.goto("/")
    # Handle the confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    initial_count = page.locator("li").count()
    page.locator(".delete-btn").first.click()

    expect(page.locator("li")).to_have_count(initial_count - 1)

def test_search_and_filter(page: Page):
    page.goto("/")

    # Search for "設計師"
    page.get_by_placeholder("搜尋職稱...").fill("設計師")
    expect(page.locator("li")).to_have_count(1)
    expect(page.locator("li")).to_contain_text("UI/UX 設計師")

    # Clear search and filter by status "暫停中"
    page.get_by_placeholder("搜尋職稱...").fill("")
    page.locator("#filter-status").select_option("暫停中")
    expect(page.locator("li")).to_have_count(1)
    expect(page.locator("li")).to_contain_text("產品經理 (Mobile)")

    # Both search and filter
    page.get_by_placeholder("搜尋職稱...").fill("設計師")
    # 設計師 is "徵才中", so searching for it with "暫停中" filter should show nothing
    expect(page.locator("li")).to_have_count(0)
