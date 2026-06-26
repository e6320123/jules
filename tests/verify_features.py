import pytest
from playwright.sync_api import Page, expect
import re

def test_add_job(page: Page):
    page.goto("/")

    # Open modal
    page.get_by_role("button", name="+ 新增職缺").click()
    expect(page.locator("#job-modal")).to_be_visible()

    # Fill in job details
    page.get_by_placeholder("職稱", exact=True).fill("測試職務")
    page.get_by_placeholder("部門", exact=True).fill("測試部門")
    page.get_by_placeholder("地點", exact=True).fill("測試地點")
    page.select_option("#job-type", "全職")
    page.select_option("#job-status", "徵才中")

    # Save
    page.get_by_role("button", name="儲存").click()

    # Verify job added
    expect(page.locator("#job-modal")).to_be_hidden()
    expect(page.locator("#job-list")).to_contain_text("測試職務")
    expect(page.locator("#job-list")).to_contain_text("測試部門")

def test_delete_job(page: Page):
    page.goto("/")

    # Find a job title to delete
    job_title = "UI/UX 設計師"

    # Setup dialog handler
    page.on("dialog", lambda dialog: dialog.accept())

    # Click delete button for specific job
    job_item = page.locator("#job-list li", has_text=job_title)
    job_item.locator(".delete-btn").click()

    # Verify job removed
    expect(page.locator("#job-list")).not_to_contain_text(job_title)

def test_search_job(page: Page):
    page.goto("/")

    search_input = page.get_by_placeholder("搜尋職稱或部門...")

    # Search for "Backend"
    search_input.fill("Backend")
    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師 (Backend)")
    expect(page.locator("#job-list")).not_to_contain_text("產品經理 (Mobile)")

    # Search for "產品部"
    search_input.fill("產品部")
    expect(page.locator("#job-list")).to_contain_text("產品經理 (Mobile)")
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師 (Backend)")

    # Clear search
    search_input.fill("")
    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師 (Backend)")
    expect(page.locator("#job-list")).to_contain_text("產品經理 (Mobile)")

def test_edit_job(page: Page):
    page.goto("/")

    job_title = "產品經理 (Mobile)"
    new_title = "資深產品經理"

    # Open edit modal
    job_item = page.locator("#job-list li", has_text=job_title)
    job_item.locator(".edit-btn").click()
    expect(page.locator("#job-modal")).to_be_visible()
    expect(page.locator("#modal-title")).to_have_text("編輯職缺")

    # Modify title and status
    page.get_by_placeholder("職稱", exact=True).fill(new_title)
    page.select_option("#job-status", "徵才中")

    # Save
    page.get_by_role("button", name="儲存").click()

    # Verify changes
    expect(page.locator("#job-modal")).to_be_hidden()
    expect(page.locator("#job-list")).to_contain_text(new_title)
    expect(page.locator("#job-list")).not_to_contain_text(job_title)

    # Verify status badge color/text change
    new_job_item = page.locator("#job-list li", has_text=new_title)
    expect(new_job_item.locator(".rounded-full")).to_have_text("徵才中")
    expect(new_job_item.locator(".rounded-full")).to_have_class(re.compile(r"bg-green-100"))
