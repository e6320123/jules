import pytest
from playwright.sync_api import Page, expect

@pytest.fixture(autouse=True)
def setup(page: Page):
    page.goto("/")

def test_add_job(page: Page):
    page.get_by_role("button", name="+ 新增職缺").click()
    page.get_by_label("職稱").fill("自動化測試工程師")
    page.get_by_label("部門").fill("品質保證部")
    page.get_by_label("地點").fill("遠端")
    page.get_by_role("button", name="儲存").click()

    expect(page.get_by_text("自動化測試工程師")).to_be_visible()
    expect(page.get_by_text("品質保證部")).to_be_visible()

def test_edit_job(page: Page):
    # Edit the first job in the list
    first_job = page.locator("#job-list li").first
    first_job.get_by_role("button", name="編輯").click()

    page.get_by_label("職稱").fill("已修改的職稱")
    page.get_by_label("狀態").select_option("已關閉")
    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-list").get_by_text("已修改的職稱")).to_be_visible()
    expect(page.locator("#job-list").get_by_text("已關閉")).to_be_visible()

def test_delete_job(page: Page):
    # Handle the confirm dialog
    page.on("dialog", lambda dialog: dialog.accept())

    initial_count = page.locator("#job-list li").count()
    page.locator("#job-list li").first.get_by_role("button", name="刪除").click()

    expect(page.locator("#job-list li")).to_have_count(initial_count - 1)

def test_search_job(page: Page):
    page.get_by_label("搜尋職缺").fill("產品經理")

    # Check if only relevant jobs are shown
    expect(page.get_by_text("產品經理 (Mobile)")).to_be_visible()
    expect(page.get_by_text("資深軟體工程師 (Backend)")).not_to_be_visible()
