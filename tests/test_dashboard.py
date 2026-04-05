import pytest
import re
from playwright.sync_api import Page, expect

@pytest.fixture(autouse=True)
def setup(page: Page, base_url: str):
    page.goto(base_url)
    # Clear localStorage to have a clean state
    page.evaluate("localStorage.clear()")
    page.reload()

def test_dashboard_initial_state(page: Page):
    """Verify the dashboard loads with default jobs."""
    expect(page.locator("h1")).to_contain_text("職缺管理面板")
    # DEFAULT_JOBS has 3 items
    expect(page.locator("#job-list li")).to_have_count(3)
    expect(page.locator("#job-count")).to_have_text("3")

def test_add_new_job(page: Page):
    """Verify adding a new job."""
    page.click("#add-job-btn")
    expect(page.locator("#job-modal")).not_to_have_class(re.compile(r"hidden"))

    page.fill("#job-title", "測試自動化工程師")
    page.fill("#job-dept", "QA部")
    page.fill("#job-loc", "遠端")
    page.select_option("#job-type", "全職")
    page.select_option("#job-status", "徵才中")

    page.click("#save-job")

    expect(page.locator("#job-modal")).to_have_class(re.compile(r"hidden"))
    expect(page.locator("#job-list li")).to_have_count(4)
    expect(page.locator("#job-count")).to_have_text("4")
    expect(page.locator("#job-list")).to_contain_text("測試自動化工程師")

def test_edit_job(page: Page):
    """Verify editing an existing job."""
    # Find the first job's edit button
    first_job_edit_btn = page.locator(".edit-btn").first
    first_job_edit_btn.click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")

    # Change the title
    page.fill("#job-title", "更新後的職稱")
    page.select_option("#job-status", "暫停中")
    page.click("#save-job")

    expect(page.locator("#job-list")).to_contain_text("更新後的職稱")
    expect(page.locator("#job-list")).to_contain_text("暫停中")

def test_delete_job(page: Page):
    """Verify deleting a job."""
    initial_count = page.locator("#job-list li").count()

    # Setup dialog handler for confirm()
    page.on("dialog", lambda dialog: dialog.accept())

    page.locator(".delete-btn").first.click()

    expect(page.locator("#job-list li")).to_have_count(initial_count - 1)
    expect(page.locator("#job-count")).to_have_text(str(initial_count - 1))
