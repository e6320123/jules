import pytest
from playwright.sync_api import Page, expect
import re
import os

# Create verification directory if it doesn't exist
VERIFY_DIR = "/home/jules/verification"
os.makedirs(VERIFY_DIR, exist_ok=True)

def test_add_job(page: Page):
    page.goto("/")
    page.get_by_role("button", name="+ 新增職缺").click()
    page.get_by_label("職稱").fill("自動化測試工程師")
    page.get_by_label("部門").fill("QA部")
    page.get_by_label("地點").fill("遠端")
    page.get_by_role("button", name="儲存").click()
    expect(page.locator("#job-list")).to_contain_text("自動化測試工程師")
    page.screenshot(path=f"{VERIFY_DIR}/after_add.png")

def test_edit_job(page: Page):
    page.goto("/")
    edit_btn = page.locator(".edit-btn").first
    edit_btn.click()
    page.get_by_label("職稱").fill("已修改的職稱")
    page.get_by_role("button", name="儲存").click()
    expect(page.locator("#job-list")).to_contain_text("已修改的職稱")
    page.screenshot(path=f"{VERIFY_DIR}/after_edit.png")

def test_search_job(page: Page):
    page.goto("/")
    page.get_by_placeholder("搜尋職稱或部門...").fill("Backend")
    expect(page.locator("#job-list")).to_contain_text("Backend")
    # Should be only one Backend job by default
    assert page.locator("#job-list li").count() == 1
    page.screenshot(path=f"{VERIFY_DIR}/search_backend.png")

def test_delete_job(page: Page):
    page.goto("/")
    page.on("dialog", lambda dialog: dialog.accept())
    page.locator(".delete-btn").first.click()
    expect(page.locator("#job-list")).not_to_contain_text("資深軟體工程師 (Backend)")
    page.screenshot(path=f"{VERIFY_DIR}/after_delete.png")

def test_validation(page: Page):
    page.goto("/")
    page.on("dialog", lambda dialog: dialog.accept())
    page.get_by_role("button", name="+ 新增職缺").click()
    page.get_by_role("button", name="儲存").click()
    expect(page.locator("#job-modal")).to_be_visible()
    page.screenshot(path=f"{VERIFY_DIR}/validation_alert.png")
