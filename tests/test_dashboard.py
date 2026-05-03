import pytest
from playwright.sync_api import expect

def test_initial_render(page):
    page.goto("/")
    expect(page.get_by_text("HR 管理系統")).to_be_visible()
    expect(page.locator("#job-list li")).to_have_count(3)

def test_add_job(page):
    page.goto("/")
    page.get_by_role("button", name="+ 新增職缺").click()

    page.get_by_label("職稱").fill("前端工程師")
    page.get_by_label("部門").fill("設計部")
    page.get_by_label("地點").fill("台北市")

    page.get_by_role("button", name="儲存", exact=True).click()

    expect(page.locator("#job-list li")).to_have_count(4)
    expect(page.get_by_text("前端工程師")).to_be_visible()

def test_edit_job(page):
    page.goto("/")
    # Edit the first job
    first_job = page.locator("#job-list li").first
    first_job.get_by_role("button", name="編輯").click()

    expect(page.get_by_text("編輯職缺")).to_be_visible()
    page.get_by_label("職稱").fill("資深後端工程師")
    page.get_by_role("button", name="儲存").click()

    expect(page.get_by_text("資深後端工程師")).to_be_visible()

def test_delete_job(page):
    page.goto("/")
    # Expect 3 initial jobs
    expect(page.locator("#job-list li")).to_have_count(3)

    # Handle confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    page.locator("#job-list li").first.get_by_role("button", name="刪除").click()

    expect(page.locator("#job-list li")).to_have_count(2)

def test_search_filter(page):
    page.goto("/")
    search_input = page.get_by_label("搜尋職缺")

    # Search for something that exists
    search_input.fill("Backend")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.get_by_text("資深軟體工程師 (Backend)")).to_be_visible()

    # Search for something else
    search_input.fill("產品")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.get_by_text("產品部")).to_be_visible()

    # Search for something that doesn't exist
    search_input.fill("不存在的職位")
    expect(page.locator("#job-list li")).to_have_count(0)
