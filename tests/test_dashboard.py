import pytest
from playwright.sync_api import Page, expect

def test_initial_load(page: Page):
    page.goto("/")
    # Check title
    expect(page).to_have_title("職缺管理面板")
    # Check default jobs (3 jobs)
    expect(page.locator("#job-list li")).to_have_count(3)
    expect(page.locator("#job-count")).to_have_text("3")

def test_search_functionality(page: Page):
    page.goto("/")
    search_input = page.get_by_placeholder("搜尋職稱或部門...")

    # Search by title
    search_input.fill("Backend")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-count")).to_have_text("1 / 3")
    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師 (Backend)")

    # Search by department
    search_input.fill("設計部")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.locator("#job-count")).to_have_text("1 / 3")
    expect(page.locator("#job-list")).to_contain_text("UI/UX 設計師")

    # Clear search
    search_input.fill("")
    expect(page.locator("#job-list li")).to_have_count(3)
    expect(page.locator("#job-count")).to_have_text("3")

def test_add_job(page: Page):
    page.goto("/")
    page.get_by_role("button", name="+ 新增職缺").click()

    expect(page.locator("#modal-title")).to_have_text("新增職缺")

    page.get_by_label("職稱", exact=True).fill("測試工程師")
    page.get_by_label("部門", exact=True).fill("品質保證部")
    page.get_by_label("地點", exact=True).fill("新竹市")

    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-modal")).to_be_hidden()
    expect(page.locator("#job-list li")).to_have_count(4)
    expect(page.locator("#job-list")).to_contain_text("測試工程師")
    expect(page.locator("#job-list")).to_contain_text("品質保證部")

def test_edit_job(page: Page):
    page.goto("/")
    # Edit the first job
    first_job = page.locator("#job-list li").first
    first_job.get_by_role("button", name="編輯").click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")

    # Check if fields are populated
    expect(page.get_by_label("職稱", exact=True)).to_have_value("資深軟體工程師 (Backend)")

    # Update title
    page.get_by_label("職稱", exact=True).fill("資深後端工程師")
    page.get_by_role("button", name="儲存").click()

    expect(page.locator("#job-modal")).to_be_hidden()
    expect(page.locator("#job-list")).to_contain_text("資深後端工程師")
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師 (Backend)")

def test_delete_job(page: Page):
    page.goto("/")

    # Handle confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    initial_count = page.locator("#job-list li").count()

    # Delete the first job
    first_job = page.locator("#job-list li").first
    first_job.get_by_role("button", name="刪除").click()

    expect(page.locator("#job-list li")).to_have_count(initial_count - 1)
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師 (Backend)")
