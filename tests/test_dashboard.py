import pytest
from playwright.sync_api import Page, expect

def test_add_job(page: Page):
    page.goto("/")

    # Click Add Job button
    page.get_by_role("button", name="+ 新增職缺").click()

    # Fill in the form
    page.get_by_label("職稱", exact=True).fill("測試工程師")
    page.get_by_label("部門", exact=True).fill("測試部")
    page.get_by_label("地點", exact=True).fill("桃園市")

    # Save
    page.get_by_role("button", name="儲存", exact=True).click()

    # Verify job is added
    expect(page.get_by_text("測試工程師")).to_be_visible()
    expect(page.get_by_text("測試部")).to_be_visible()
    expect(page.get_by_text("桃園市")).to_be_visible()

def test_edit_job(page: Page):
    page.goto("/")

    # Find a job and click Edit
    job_item = page.locator("#job-list li").first
    job_item.get_by_role("button", name="編輯").click()

    # Change title
    page.get_by_label("職稱", exact=True).fill("資深測試工程師")
    page.get_by_role("button", name="儲存", exact=True).click()

    # Verify change
    expect(page.get_by_text("資深測試工程師")).to_be_visible()

def test_search_job(page: Page):
    page.goto("/")

    # Initially 3 jobs (default)
    expect(page.locator("#job-list li")).to_have_count(3)

    # Search for "Backend"
    page.get_by_placeholder("搜尋職稱或部門...").fill("Backend")

    # Verify filtered results
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.get_by_text("1 / 3")).to_be_visible()
    expect(page.get_by_text("資深軟體工程師 (Backend)")).to_be_visible()

def test_delete_job(page: Page):
    page.goto("/")

    # Accept dialog automatically
    page.on("dialog", lambda dialog: dialog.accept())

    # Initial count
    initial_count = page.locator("#job-list li").count()

    # Delete the first job
    page.locator("#job-list li").first.get_by_role("button", name="刪除").click()

    # Verify count decreased
    expect(page.locator("#job-list li")).to_have_count(initial_count - 1)
