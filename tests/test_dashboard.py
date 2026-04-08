import pytest
from playwright.sync_api import Page, expect

def test_dashboard_title(page: Page):
    page.goto("/")
    expect(page).to_have_title("職缺管理面板")
    expect(page.locator("h1")).to_have_text("職缺管理面板")

def test_add_job(page: Page):
    page.goto("/")
    page.get_by_role("button", name="+ 新增職缺").click()

    page.get_by_label("職稱").fill("測試職缺")
    page.get_by_label("部門").fill("測試部門")
    page.get_by_label("地點").fill("測試地點")
    page.get_by_label("類型").select_option("兼職")
    page.get_by_label("狀態").select_option("暫停中")

    page.get_by_role("button", name="儲存").click()

    # Verify new job appears in the list
    expect(page.locator("#job-list")).to_contain_text("測試職缺")
    expect(page.locator("#job-list")).to_contain_text("測試部門")
    expect(page.locator("#job-list")).to_contain_text("暫停中")
    expect(page.locator("#job-count")).to_have_text("4")

def test_edit_job(page: Page):
    page.goto("/")
    # Click the first edit button
    page.locator(".edit-btn").first.click()

    # Modal should be open with "編輯職缺" title
    expect(page.locator("#modal-title")).to_have_text("編輯職缺")

    # Change title
    page.get_by_label("職稱").fill("已編輯職稱")
    page.get_by_role("button", name="儲存").click()

    # Verify change
    expect(page.locator("#job-list")).to_contain_text("已編輯職稱")

def test_search_job(page: Page):
    page.goto("/")
    search_input = page.get_by_placeholder("搜尋職稱或部門...")
    search_input.fill("資深")

    # Should only show 1 job (資深軟體工程師)
    expect(page.locator("#job-list > li")).to_have_count(1)
    expect(page.locator("#job-list")).to_contain_text("資深軟體工程師")

    search_input.fill("不存在的部門")
    expect(page.locator("#job-list > li")).to_have_count(0)

def test_delete_job(page: Page):
    page.goto("/")
    initial_count = page.locator("#job-list > li").count()

    # Handle the confirm dialog
    page.once("dialog", lambda dialog: dialog.accept())
    page.locator(".delete-btn").first.click()

    # Verify count decreased
    expect(page.locator("#job-list > li")).to_have_count(initial_count - 1)

def test_xss_protection(page: Page):
    page.goto("/")
    page.get_by_role("button", name="+ 新增職缺").click()

    xss_payload = '<img src=x onerror=alert("XSS")>'
    page.get_by_label("職稱").fill(xss_payload)
    page.get_by_label("部門").fill(xss_payload)
    page.get_by_label("地點").fill(xss_payload)

    # We should NOT see an alert
    page.on("dialog", lambda dialog: pytest.fail("XSS Vulnerability detected! Alert dialog appeared."))

    page.get_by_role("button", name="儲存").click()

    # The payload should be escaped and visible as text
    expect(page.locator("#job-list")).to_contain_text(xss_payload)

    # Ensure no img tag with the payload exists
    img_count = page.locator('img[onerror*="XSS"]').count()
    assert img_count == 0
