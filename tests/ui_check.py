# Browser check for screen behavior (run with a local server on :8765 serving app/). Not part of CI.
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        results = {}
        # Age gate: "No" moves focus to the message
        page = await (await b.new_context()).new_page()
        await page.goto("http://localhost:8765/")
        await page.get_by_role("button", name="No").click()
        results["no_focuses_message"] = await page.evaluate("document.activeElement?.textContent?.startsWith('Sorry') === true")
        # "Yes" disables both buttons and says it is loading
        page = await (await b.new_context()).new_page()
        async def slow(route):
            await asyncio.sleep(1.5)
            await route.continue_()
        await page.route("**/data/strains.json", slow)
        await page.goto("http://localhost:8765/")
        await page.get_by_role("button", name="Yes, I'm 21+").click()
        await page.wait_for_timeout(300)
        results["yes_shows_loading"] = await page.evaluate("[...document.querySelectorAll('.gate button')].every(b => b.disabled) && document.activeElement?.textContent?.startsWith('Loading')")
        await page.wait_for_selector("#q", timeout=10000)
        # Search box semantics and no live region on the whole card
        results["combobox_hints"] = await page.evaluate("document.querySelector('#q').getAttribute('aria-autocomplete') === 'list' && !document.querySelector('#q').hasAttribute('role')")
        results["result_not_live"] = await page.evaluate("!document.querySelector('#result').hasAttribute('aria-live')")
        await page.fill("#q", "Blue Dre")
        await page.wait_for_timeout(200)
        results["suggestion_count_announced"] = await page.evaluate("/suggestion/.test(document.querySelector('#suggest-status')?.textContent ?? '')")
        # Focus ring on a suggestion is visible
        await page.keyboard.press("ArrowDown")
        results["focus_ring"] = await page.evaluate("getComputedStyle(document.activeElement).outlineStyle !== 'none'")
        # Tapping the suggestion for the card already open closes the list
        await page.keyboard.press("Enter")
        await page.wait_for_timeout(300)
        await page.fill("#q", "Blue Dream")
        await page.wait_for_timeout(200)
        await page.locator(".suggestions button", has_text="Blue Dream").first.click()
        await page.wait_for_timeout(300)
        results["same_card_closes_list"] = await page.evaluate("document.querySelectorAll('.suggestions li').length === 0")
        print(results, "ALL OK" if all(results.values()) else "FAILING")
        await b.close()
asyncio.run(main())
