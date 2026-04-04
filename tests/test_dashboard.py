import pytest
from playwright.sync_api import Page, expect

@pytest.fixture(scope="function", autouse=True)
def before_each(page: Page, base_url: str):
    page.goto(base_url)
    # Clear localStorage to start with a fresh state (DEFAULT_JOBS will be used)
    page.evaluate("localStorage.clear()")
    page.reload()

def test_add_job(page: Page):
    # Click add button
    page.click("#add-job-btn")

    # Fill in details
    page.fill("#job-title", "測試工程師")
    page.fill("#job-dept", "QA部")
    page.fill("#job-loc", "台中市")
    page.select_option("#job-type", "全職")
    page.select_option("#job-status", "徵才中")

    # Click save
    page.click("#save-job")

    # Verify new job appears
    expect(page.locator("#job-list")).to_contain_text("測試工程師")
    expect(page.locator("#job-list")).to_contain_text("QA部")
    expect(page.locator("#job-count")).to_have_text("4")

def test_edit_job(page: Page):
    # Click edit on the first job (id: 1, title: '資深軟體工程師 (Backend)')
    # Note: Our default jobs are unshifted if we add new ones, but here we start with 3.
    # The first one should have the edit button.
    first_job_edit_btn = page.locator(".edit-btn").first
    first_job_edit_btn.click()

    # Verify modal title and existing value
    expect(page.locator("#modal-title")).to_have_text("編輯職缺")
    expect(page.locator("#job-title")).to_have_value("資深軟體工程師 (Backend)")

    # Change values
    page.fill("#job-title", "資深架構師")
    page.select_option("#job-status", "暫停中")

    # Save
    page.click("#save-job")

    # Verify update
    expect(page.locator("#job-list")).to_contain_text("資深架構師")
    expect(page.locator("#job-list")).to_contain_text("暫停中")
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師 (Backend)")

def test_delete_job(page: Page):
    # Get current count
    count_text = page.locator("#job-count").inner_text()
    initial_count = int(count_text)

    # Click delete on the first job
    # We need to handle the confirm dialog
    page.once("dialog", lambda dialog: dialog.accept())
    page.locator(".delete-btn").first.click()

    # Verify count decreased
    expect(page.locator("#job-count")).to_have_text(str(initial_count - 1))

def test_modal_reset_on_add(page: Page):
    # Open edit modal for first job
    page.locator(".edit-btn").first.click()
    expect(page.locator("#job-title")).not_to_have_value("")

    # Close modal
    page.click("#close-modal")

    # Open add modal
    page.click("#add-job-btn")

    # Verify fields are empty/default
    expect(page.locator("#job-title")).to_have_value("")
    expect(page.locator("#job-id")).to_have_value("")
    expect(page.locator("#modal-title")).to_have_text("新增職缺")
