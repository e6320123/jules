import pytest
from playwright.sync_api import sync_playwright
import time
import os
import re

@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        yield browser
        browser.close()

@pytest.fixture
def page(browser):
    page = browser.new_page()
    # Reset localStorage for each test
    page.goto("http://localhost:3000")
    page.evaluate("localStorage.clear()")
    page.reload()
    yield page
    page.close()

def test_add_job(page):
    page.goto("http://localhost:3000")

    # Click Add Job button
    page.click("#add-job-btn")

    # Fill in the form
    page.fill("#job-title", "Test Job")
    page.fill("#job-dept", "Test Dept")
    page.fill("#job-loc", "Test Loc")
    page.select_option("#job-type", "全職")
    page.select_option("#job-status", "徵才中")

    # Save
    page.click("#save-job")

    # Verify the job is added
    job_item = page.locator("#job-list li").first
    assert "Test Job" in job_item.inner_text()
    assert "Test Dept" in job_item.inner_text()
    assert "徵才中" in job_item.inner_text()

    # Verify count
    count = page.locator("#job-count").inner_text()
    # Initial DEFAULT_JOBS is 3, + 1 = 4
    assert int(count) == 4

def test_search_job(page):
    page.goto("http://localhost:3000")

    # Search for a specific job
    search_input = page.locator("#search-input")
    search_input.fill("Backend")

    # Verify only matching jobs are shown
    job_items = page.locator("#job-list li")
    assert job_items.count() == 1
    assert "Backend" in job_items.first.inner_text()

    # Clear search
    search_input.fill("")
    assert job_items.count() == 3

def test_edit_job(page):
    page.goto("http://localhost:3000")

    # Click edit on the first job (資深軟體工程師 (Backend))
    first_job = page.locator("#job-list li").first
    first_job.locator(".edit-btn").click()

    # Verify modal is populated
    assert page.locator("#modal-title").inner_text() == "編輯職缺"
    assert page.input_value("#job-title") == "資深軟體工程師 (Backend)"

    # Modify fields
    page.fill("#job-title", "Updated Job Title")
    page.select_option("#job-status", "已結束")

    # Save
    page.click("#save-job")

    # Verify updates in the list
    updated_job = page.locator("#job-list li").first
    assert "Updated Job Title" in updated_job.inner_text()
    assert "已結束" in updated_job.inner_text()

def test_delete_job(page):
    page.goto("http://localhost:3000")

    # Initial count
    initial_count = int(page.locator("#job-count").inner_text())

    # Handle the confirmation dialog
    page.on("dialog", lambda dialog: dialog.accept())

    # Click delete on the first job
    first_job = page.locator("#job-list li").first
    job_title = first_job.locator("p.text-lg").inner_text()
    first_job.locator(".delete-btn").click()

    # Verify job is removed
    new_count = int(page.locator("#job-count").inner_text())
    assert new_count == initial_count - 1

    # Ensure the deleted job title is no longer present
    # Using regex for exact match to avoid substring issues
    assert page.locator("#job-list").get_by_text(re.compile(f"^{re.escape(job_title)}$")).count() == 0
