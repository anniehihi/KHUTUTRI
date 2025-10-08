from playwright.async_api import async_playwright

async def crawl_replies(tweet_url: str, usernames: list[str]):
    results = {"done": [], "missing": []}
    found_users = set()

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(tweet_url, timeout=60000)

        # Scroll nhiều lần để load reply
        for _ in range(10):
            await page.mouse.wheel(0, 2000)
            await page.wait_for_timeout(2000)

        # Quét toàn bộ thẻ chứa @username
        elements = await page.query_selector_all("a[href^='/' i]")
        for el in elements:
            href = await el.get_attribute("href")
            if href and href.startswith("/") and len(href) > 1:
                uname = href.split("/")[1].lower()
                if uname not in ["home","explore","notifications","messages","i","hashtag"]:
                    found_users.add(uname)

        await browser.close()

    # So sánh
    for u in usernames:
        if u.lower() in found_users:
            results["done"].append(u)
        else:
            results["missing"].append(u)

    return results
