from uuid import uuid4

from playwright.sync_api import expect, sync_playwright


BASE_URL = "http://127.0.0.1:8000"


def test_user_can_manage_calculation_history():
    username = f"history_{uuid4().hex[:10]}"
    email = f"{username}@example.com"
    password = "TestPassword123!"

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(base_url=BASE_URL)

        # Create an account for this run, then sign in through the browser.
        registration = page.request.post(
            "/register",
            data={"username": username, "email": email, "password": password},
        )
        assert registration.status == 201

        page.goto("/login")
        page.get_by_label("Email").fill(email)
        page.get_by_label("Password", exact=True).fill(password)
        page.get_by_role("button", name="Sign in").click()
        expect(page.locator("#login-message")).to_contain_text(username)
        page.get_by_role("link", name="View my calculations").click()

        history = page.locator("#calculation-list")
        expect(history).to_have_text("No saved calculations yet.")

        first = page.get_by_label("First number")
        second = page.get_by_label("Second number")
        operation = page.get_by_label("Operation")
        add = page.get_by_role("button", name="Add calculation", exact=True)

        # Add two records so we can verify that deleting one preserves the other.
        first.fill("7")
        operation.select_option("Sub")
        second.fill("3")
        add.click()
        original = history.get_by_role("listitem").filter(has_text="7 − 3 = 4")
        expect(original).to_be_visible()

        first.fill("9")
        operation.select_option("Add")
        second.fill("1")
        add.click()
        other = history.get_by_role("listitem").filter(has_text="9 + 1 = 10")
        expect(other).to_be_visible()

        # Read the first calculation and capture its ID before editing it.
        original.get_by_role("button", name="View").click()
        details = page.locator("#detail-text")
        expect(details).to_contain_text("7 − 3 = 4")
        record_label = details.inner_text().split(":", 1)[0]

        # Edit, refresh, and verify that the same record has the updated result.
        original.get_by_role("button", name="Edit").click()
        operation.select_option("Multiply")
        page.get_by_role("button", name="Save changes").click()
        updated = history.get_by_role("listitem").filter(has_text="7 × 3 = 21")
        expect(updated).to_be_visible()

        page.reload()
        updated.get_by_role("button", name="View").click()
        expect(details).to_have_text(f"{record_label}: 7 × 3 = 21")

        # Confirm deletion, then reload to verify only the second record remains.
        page.once("dialog", lambda dialog: dialog.accept())
        updated.get_by_role("button", name="Delete").click()
        expect(page.locator("#message")).to_contain_text("deleted.")
        page.reload()
        expect(other).to_be_visible()
        expect(history.get_by_role("listitem")).to_have_count(1)

        browser.close()
def sign_in_to_history(page):
    username = f"history_{uuid4().hex[:10]}"
    email = f"{username}@example.com"
    password = "TestPassword123!"

    response = page.request.post(
        "/register",
        data={"username": username, "email": email, "password": password},
    )
    assert response.status == 201

    page.goto("/login")
    page.get_by_label("Email").fill(email)
    page.get_by_label("Password", exact=True).fill(password)
    page.get_by_role("button", name="Sign in").click()
    expect(page.locator("#login-message")).to_contain_text(username)
    page.get_by_role("link", name="View my calculations").click()
    expect(page.locator("#calculation-list")).to_have_text(
        "No saved calculations yet."
    )


def test_division_by_zero_shows_error():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(base_url=BASE_URL)
        sign_in_to_history(page)

        page.get_by_label("First number").fill("8")
        page.get_by_label("Operation").select_option("Divide")
        page.get_by_label("Second number").fill("0")
        page.get_by_role("button", name="Add calculation", exact=True).click()

        expect(page.locator("#message")).to_have_text("Cannot divide by zero.")
        page.reload()
        expect(page.locator("#calculation-list")).to_have_text(
            "No saved calculations yet."
        )
        browser.close()


def test_signed_out_user_is_redirected_to_login():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(base_url=BASE_URL)

        page.goto("/history")
        expect(page).to_have_url(f"{BASE_URL}/login")
        expect(page.get_by_role("button", name="Sign in")).to_be_visible()

        response = page.request.get("/calculations")
        assert response.status == 401
        browser.close()


def test_history_displays_api_error():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(base_url=BASE_URL)
        sign_in_to_history(page)

        # Simulate a failed history request so the error is reproducible.
        page.route(
            "**/calculations",
            lambda route: route.fulfill(
                status=503,
                content_type="application/json",
                body='{"detail":"Calculation history is temporarily unavailable."}',
            ),
        )
        page.reload()

        expect(page.locator("#message")).to_have_text(
            "Calculation history is temporarily unavailable."
        )
        browser.close()