import pytest
from playwright.sync_api import Page, expect

def test_dashboard_initial_load(page: Page):
    # Go to the local server
    page.goto("http://localhost:3000")

    # Check title
    expect(page).to_have_title("職缺管理面板")

    # Check if default jobs are rendered
    # { id: 1, title: '資深軟體工程師 (Backend)', dept: '研發部', loc: '台北市', type: '全職', status: '徵才中', date: '2023-10-25' },
    # { id: 2, title: '產品經理 (Mobile)', dept: '產品部', loc: '台北市', type: '全職', status: '暫停中', date: '2023-10-20' },
    # { id: 3, title: 'UI/UX 設計師', dept: '設計部', loc: '遠端', type: '約聘', status: '徵才中', date: '2023-10-26' }

    expect(page.get_by_text("資深軟體工程師 (Backend)")).to_be_visible()
    expect(page.get_by_text("產品經理 (Mobile)")).to_be_visible()
    expect(page.get_by_text("UI/UX 設計師")).to_be_visible()

    # Check job count
    expect(page.locator("#job-count")).to_have_text("3")

def test_add_job(page: Page):
    page.goto("http://localhost:3000")

    # Click add button
    page.click("#add-job-btn")

    # Fill form
    page.fill("#job-title", "測試職缺")
    page.fill("#job-dept", "測試部門")
    page.fill("#job-loc", "測試地點")

    # Save
    page.click("#save-job")

    # Check if new job is in the list
    expect(page.get_by_text("測試職缺")).to_be_visible()
    expect(page.get_by_text("測試部門")).to_be_visible()

    # Check job count updated
    expect(page.locator("#job-count")).to_have_text("4")

def test_delete_job(page: Page):
    page.goto("http://localhost:3000")

    # Get initial count
    initial_count = 3

    # Click delete on the first item
    first_delete_btn = page.locator(".delete-btn").first
    first_delete_btn.click()

    # Check job count decreased
    expect(page.locator("#job-count")).to_have_text(str(initial_count - 1))
