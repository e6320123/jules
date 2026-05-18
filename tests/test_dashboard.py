import pytest
from playwright.sync_api import Page, expect

@pytest.fixture(autouse=True)
def setup(page: Page):
    page.goto("/")

def test_dashboard_title(page: Page):
    expect(page).to_have_title("職缺管理面板")
    expect(page.get_by_text("HR 管理系統")).to_be_visible()

def test_add_job(page: Page):
    initial_count_text = page.locator("#job-count").inner_text()
    # Handle the "x / y" format if it exists, but initially it should be just a number
    initial_count = int(initial_count_text.split('/')[-1].strip())

    page.get_by_role("button", name="+ 新增職缺").click()

    # Use ID to be specific
    page.locator("#job-title").fill("測試工程師")
    page.locator("#job-dept").fill("測試部")
    page.locator("#job-loc").fill("台北市")
    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-list")).to_contain_text("測試工程師")
    # Verify count increased
    new_count_text = page.locator("#job-count").inner_text()
    new_count = int(new_count_text.split('/')[-1].strip())
    assert new_count == initial_count + 1

def test_search_job(page: Page):
    # Add a specific job to search for
    page.get_by_role("button", name="+ 新增職缺").click()
    page.locator("#job-title").fill("UniqueJobTitle")
    page.locator("#job-dept").fill("UniqueDept")
    page.locator("#job-loc").fill("UniqueLoc")
    page.get_by_role("button", name="儲存").click()

    # Search for it
    search_input = page.locator("#search-input")
    search_input.fill("UniqueJobTitle")

    expect(page.locator("#job-list")).to_contain_text("UniqueJobTitle")
    # Should show "1 / Total"
    expect(page.locator("#job-count")).to_contain_text("1 /")

    # Search for something that doesn't exist
    search_input.fill("NonExistentJob")
    expect(page.locator("#job-list")).not_to_contain_text("UniqueJobTitle")
    expect(page.locator("#job-count")).to_contain_text("0 /")

def test_edit_job(page: Page):
    # Edit the first job
    first_job = page.locator("#job-list li").first
    first_job.get_by_role("button", name="編輯").click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")

    page.locator("#job-title").fill("已修改的職稱")
    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-list")).to_contain_text("已修改的職稱")

def test_delete_job(page: Page):
    initial_count_text = page.locator("#job-count").inner_text()
    initial_count = int(initial_count_text.split('/')[-1].strip())

    # Handle the confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    first_job = page.locator("#job-list li").first
    first_job.get_by_role("button", name="刪除").click()

    new_count_text = page.locator("#job-count").inner_text()
    new_count = int(new_count_text.split('/')[-1].strip())
    assert new_count == initial_count - 1
