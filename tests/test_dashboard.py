import pytest
from playwright.sync_api import Page, expect

def test_dashboard_initial_state(page: Page):
    page.goto("/")
    expect(page.get_by_text("職缺管理面板")).to_be_visible()
    expect(page.locator("#job-count")).to_have_text("3")

def test_add_job(page: Page):
    page.goto("/")
    page.get_by_role("button", name="+ 新增職缺").click()

    expect(page.locator("#modal-title")).to_have_text("新增職缺")

    page.get_by_label("職稱", exact=True).fill("測試工程師")
    page.get_by_label("部門", exact=True).fill("QA 部")
    page.get_by_label("地點", exact=True).fill("新竹市")
    page.get_by_label("狀態", exact=True).select_option("暫停中")

    page.get_by_role("button", name="儲存").click()

    expect(page.get_by_text("測試工程師")).to_be_visible()
    expect(page.get_by_text("QA 部 · 新竹市 · 全職")).to_be_visible()
    expect(page.locator("#job-list")).to_contain_text("暫停中")
    expect(page.locator("#job-count")).to_have_text("4")

def test_edit_job(page: Page):
    page.goto("/")
    # Click edit for the first job (資深軟體工程師)
    first_job = page.locator("#job-list li").first
    first_job.get_by_role("button", name="編輯").click()

    expect(page.locator("#modal-title")).to_have_text("編輯職缺")
    expect(page.get_by_label("職稱", exact=True)).to_have_value("資深軟體工程師 (Backend)")

    page.get_by_label("職稱", exact=True).fill("架構師")
    page.get_by_label("狀態", exact=True).select_option("已關閉")
    page.get_by_role("button", name="儲存").click()

    expect(page.get_by_text("架構師")).to_be_visible()
    expect(page.locator("#job-list")).to_contain_text("已關閉")
    expect(page.get_by_text("資深軟體工程師 (Backend)")).not_to_be_visible()

def test_search_job(page: Page):
    page.goto("/")
    search_input = page.get_by_placeholder("搜尋職稱、部門或地點...")

    # Search for "設計"
    search_input.fill("設計")
    expect(page.locator("#job-list li")).to_have_count(1)
    expect(page.get_by_text("UI/UX 設計師")).to_be_visible()
    expect(page.locator("#job-count")).to_have_text("1 / 3")

    # Clear search
    search_input.fill("")
    expect(page.locator("#job-list li")).to_have_count(3)
    expect(page.locator("#job-count")).to_have_text("3")

def test_delete_job(page: Page):
    page.goto("/")
    # Set up dialog handler to accept the confirm dialog
    page.on("dialog", lambda dialog: dialog.accept())

    first_job = page.locator("#job-list li").first
    job_title = first_job.locator("p.text-lg").inner_text()

    first_job.get_by_role("button", name="刪除").click()

    expect(page.get_by_text(job_title)).not_to_be_visible()
    expect(page.locator("#job-count")).to_have_text("2")
