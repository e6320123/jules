import pytest
from playwright.sync_api import Page, expect

@pytest.fixture(scope="module", autouse=True)
def setup():
    # Setup can be used to clear localStorage if needed, but for now we rely on fresh page loads
    pass

def test_initial_load(page: Page, base_url: str):
    page.goto(base_url)
    expect(page.get_by_text("HR 管理系統")).to_be_visible()
    expect(page.get_by_text("共有 3 個職缺")).to_be_visible()

def test_add_job(page: Page, base_url: str):
    page.goto(base_url)
    page.get_by_role("button", name="+ 新增職缺").click()

    expect(page.get_by_role("heading", name="新增職缺")).to_be_visible()

    page.get_by_label("職稱").fill("自動化測試工程師")
    page.get_by_label("部門").fill("品質保證部")
    page.get_by_label("地點").fill("遠端")

    page.get_by_role("button", name="儲存", exact=True).click()

    expect(page.get_by_text("自動化測試工程師")).to_be_visible()
    expect(page.get_by_text("品質保證部 · 遠端 · 全職")).to_be_visible()
    expect(page.get_by_text("共有 4 個職缺")).to_be_visible()

def test_search_job(page: Page, base_url: str):
    page.goto(base_url)
    # Reset state might be needed if tests share same storage, but let's assume fresh for now or filter existing
    search_input = page.get_by_placeholder("搜尋職稱或部門...")
    search_input.fill("Backend")

    expect(page.get_by_text("資深軟體工程師 (Backend)")).to_be_visible()
    expect(page.get_by_text("產品經理 (Mobile)")).not_to_be_visible()
    expect(page.get_by_text("1 / 3 個職缺")).to_be_visible()

def test_edit_job(page: Page, base_url: str):
    page.goto(base_url)

    # Click edit on the first item
    first_job = page.locator("#job-list li").first
    first_job.get_by_role("button", name="編輯").click()

    expect(page.get_by_role("heading", name="編輯職缺")).to_be_visible()

    page.get_by_label("職稱").fill("已修改的職稱")
    page.get_by_role("button", name="儲存", exact=True).click()

    expect(page.get_by_text("已修改的職稱")).to_be_visible()

def test_delete_job(page: Page, base_url: str):
    page.goto(base_url)

    # Setup dialog handler
    page.on("dialog", lambda dialog: dialog.accept())

    job_to_delete = page.get_by_text("UI/UX 設計師")
    expect(job_to_delete).to_be_visible()

    # Click delete on UI/UX Designer item
    page.locator("li").filter(has_text="UI/UX 設計師").get_by_role("button", name="刪除").click()

    expect(job_to_delete).not_to_be_visible()
    expect(page.get_by_text("共有 2 個職缺")).to_be_visible()
