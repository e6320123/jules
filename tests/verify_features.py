import pytest
from playwright.sync_api import Page, expect
import re

def test_initial_rendering(page: Page, base_url: str):
    page.goto(base_url)
    expect(page.get_by_role("heading", name="職缺管理面板")).to_be_visible()
    # Check if default jobs are rendered
    expect(page.locator("#job-list li")).to_have_count(3)
    expect(page.get_by_text("資深軟體工程師 (Backend)")).to_be_visible()

def test_add_job(page: Page, base_url: str):
    page.goto(base_url)
    page.get_by_role("button", name="+ 新增職缺").click()

    expect(page.locator("#modal-title")).to_have_text("新增職缺")

    page.get_by_label("職稱").fill("前端工程師")
    page.get_by_label("部門").fill("技術部")
    page.get_by_label("地點").fill("台北市")
    page.get_by_label("職位類型").select_option("全職")
    page.get_by_label("狀態").select_option("徵才中")

    page.get_by_role("button", name="儲存").click()

    expect(page.get_by_text("前端工程師")).to_be_visible()
    expect(page.locator("#job-list li")).to_have_count(4)

def test_edit_job(page: Page, base_url: str):
    page.goto(base_url)

    # Click edit on the first job
    first_job = page.locator("#job-list li").first
    first_job.get_by_role("button", name="編輯").click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")

    page.get_by_label("職稱").fill("資深後端工程師")
    page.get_by_role("button", name="儲存").click()

    expect(page.get_by_text("資深後端工程師")).to_be_visible()
    expect(page.get_by_text("資深軟體工程師 (Backend)")).not_to_be_visible()

def test_delete_job(page: Page, base_url: str):
    page.goto(base_url)

    # Handle confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    initial_count = page.locator("#job-list li").count()

    # Delete the first job
    page.locator("#job-list li").first.get_by_role("button", name="刪除").click()

    expect(page.locator("#job-list li")).to_have_count(initial_count - 1)

def test_search_job(page: Page, base_url: str):
    page.goto(base_url)

    search_input = page.get_by_label("搜尋職缺")
    search_input.fill("UI/UX")

    # Should only show the UI/UX Designer job
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.get_by_text("UI/UX 設計師")).to_be_visible()
    expect(page.get_by_text("產品經理 (Mobile)")).not_to_be_visible()

    search_input.fill("")
    expect(page.locator("#job-list li")).to_have_count(3)
