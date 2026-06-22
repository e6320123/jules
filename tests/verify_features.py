import pytest
from playwright.sync_api import Page, expect
import re

@pytest.fixture(autouse=True)
def setup(page: Page, base_url: str):
    page.goto(base_url)
    # Clear localStorage to ensure a clean state
    page.evaluate("localStorage.clear()")
    page.reload()

def test_add_job(page: Page):
    page.get_by_role("button", name="+ 新增職缺").click()
    page.get_by_label("職稱").fill("測試工程師")
    page.get_by_label("部門").fill("品質保證部")
    page.get_by_label("地點").fill("遠端")
    page.get_by_label("職位類型").select_option("全職")
    page.get_by_label("狀態").select_option("徵才中")
    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-list")).to_contain_text("測試工程師")
    expect(page.locator("#job-list")).to_contain_text("品質保證部")
    expect(page.locator("#job-count")).to_have_text("4") # 3 default + 1 new

def test_search_job(page: Page):
    # Search for default job
    search_input = page.get_by_placeholder("搜尋職稱或部門...")
    search_input.fill("研發部")

    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師 (Backend)")
    expect(page.locator("#job-list")).not_to_contain_text("產品經理 (Mobile)")
    expect(page.locator("#job-count")).to_have_text("1")

def test_edit_job(page: Page):
    # Edit the first job
    first_job_item = page.locator("#job-list li").first
    first_job_item.get_by_role("button", name="編輯").click()

    page.get_by_label("職稱").fill("資深後端工程師")
    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-list")).to_contain_text("資深後端工程師")
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師 (Backend)")

def test_delete_job(page: Page):
    # Handle the confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    initial_count = page.locator("#job-list li").count()
    page.locator("#job-list li").first.get_by_role("button", name="刪除").click()

    expect(page.locator("#job-list li")).to_have_count(initial_count - 1)
    expect(page.locator("#job-count")).to_have_text(str(initial_count - 1))
