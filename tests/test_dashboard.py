import pytest
from playwright.sync_api import Page, expect

@pytest.fixture(autouse=True)
def setup(page: Page, base_url: str):
    page.goto(base_url)
    # Clear localStorage to start fresh
    page.evaluate("localStorage.clear()")
    page.reload()

def test_initial_listing(page: Page):
    # Default jobs should be there after clear + reload (since JS initializes them if storage is empty)
    expect(page.get_by_text("資深軟體工程師 (Backend)")).to_be_visible()
    expect(page.get_by_text("產品經理 (Mobile)")).to_be_visible()
    expect(page.get_by_text("UI/UX 設計師")).to_be_visible()
    expect(page.locator("#job-count")).to_have_text("3")

def test_add_job(page: Page):
    page.get_by_role("button", name="+ 新增職缺").click()
    page.get_by_placeholder("例如：資深工程師").fill("測試工程師")
    page.get_by_placeholder("例如：研發部").fill("品質保證部")
    page.get_by_placeholder("例如：台北市").fill("台中市")
    page.get_by_label("工作類型").select_option("實習")
    page.get_by_label("狀態").select_option("徵才中")
    page.get_by_role("button", name="儲存").click()

    expect(page.get_by_text("測試工程師")).to_be_visible()
    expect(page.get_by_text("品質保證部 · 台中市 · 實習")).to_be_visible()
    expect(page.locator("#job-count")).to_have_text("4")

def test_edit_job(page: Page):
    # Edit the first job
    page.locator(".edit-btn").first.click()
    expect(page.get_by_text("編輯職缺")).to_be_visible()

    page.get_by_placeholder("例如：資深工程師").fill("更新後的職稱")
    page.get_by_label("狀態").select_option("已關閉")
    page.get_by_role("button", name="更新").click()

    expect(page.get_by_text("更新後的職稱")).to_be_visible()
    # Use locator within job-list to avoid matching the select option in the hidden modal
    expect(page.locator("#job-list").get_by_text("已關閉")).to_be_visible()

def test_delete_job(page: Page):
    # Set up confirmation dialog handler
    page.on("dialog", lambda dialog: dialog.accept())

    initial_count = page.locator("#job-count").inner_text()
    page.locator(".delete-btn").first.click()

    # Wait for the UI to update
    expect(page.locator("#job-count")).to_have_text(str(int(initial_count) - 1))
    expect(page.get_by_text("資深軟體工程師 (Backend)")).not_to_be_visible()

def test_delete_job_cancel(page: Page):
    # Set up cancellation handler
    page.on("dialog", lambda dialog: dialog.dismiss())

    initial_count = page.locator("#job-count").inner_text()
    page.locator(".delete-btn").first.click()

    # Count should remain the same
    expect(page.locator("#job-count")).to_have_text(initial_count)
    expect(page.get_by_text("資深軟體工程師 (Backend)")).to_be_visible()
