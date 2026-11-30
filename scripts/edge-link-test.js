#!/usr/bin/env node
/**
 * Real-browser click test for article links.
 *
 * Launches the Microsoft Edge binary with a throwaway profile, loads the
 * post shell page, finds the article iframe, and performs a trusted CDP
 * click on every external link in the article body, one at a time. Each
 * link's verdict comes from the tabs that actually opened, observed at the
 * browser level (targetcreated) — which sees every opened tab, unlike
 * extension-based tools.
 *
 * Usage (from the repository root):
 *   node scripts/edge-link-test.js <slug>
 *
 * One-off setup:
 *   cd .tmp/edge-cdp && npm i puppeteer-core
 *
 * Exit codes: 0 = every link opened a tab; 2 = at least one failure.
 */

const path = require("path");

const puppeteer = require(
  path.resolve(".tmp/edge-cdp/node_modules/puppeteer-core")
);

const EDGE =
  "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge";
const POSTS = "https://prompt-cult.github.io/prompt-cult/posts/";
const PROFILE = path.resolve(".tmp/edge-cdp/profile");

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

(async () => {
  const slug = process.argv[2];
  if (!slug) {
    console.error("usage: node scripts/edge-link-test.js <slug>");
    process.exit(1);
  }
  const shellUrl = `${POSTS}${slug}.html`;
  const articleUrl = `${POSTS}${slug}-article.html`;

  const browser = await puppeteer.launch({
    executablePath: EDGE,
    headless: false,
    defaultViewport: null,
    userDataDir: PROFILE,
    args: ["--no-first-run", "--no-default-browser-check"],
  });

  const pageUrls = () =>
    browser
      .targets()
      .filter((t) => t.type() === "page")
      .map((t) => t.url());

  try {
    const [initial] = await browser.pages();
    const page = initial || (await browser.newPage());
    await page.goto(shellUrl, { waitUntil: "networkidle2", timeout: 60000 });
    await page.waitForSelector("iframe", { timeout: 15000 });
    await sleep(1200);

    const frame = page
      .frames()
      .find((f) => (f.url() || "") === articleUrl);
    if (!frame) {
      throw new Error(`article frame not found: ${articleUrl}`);
    }

    const hrefs = await frame.$$eval(
      'a[href^="http"]',
      (anchors) => [...new Set(anchors.map((a) => a.getAttribute("href")))]
    );
    console.log(`${slug}: ${hrefs.length} unique external link(s)`);

    const results = [];
    for (const href of hrefs) {
      const before = new Set(pageUrls());
      await frame.click(`a[href="${href}"]`);
      await sleep(2500);
      const opened = pageUrls().find(
        (u) => !before.has(u) && u !== shellUrl && u !== "about:blank"
      );
      const pass = Boolean(opened);
      results.push({ href, pass, opened: opened || null });
      console.log(
        `${pass ? "PASS" : "FAIL"}  ${href}${opened ? ` -> ${opened}` : ""}`
      );
      const popup = browser
        .targets()
        .find((t) => t.type() === "page" && t.url() === opened);
      if (popup) {
        const popupPage = await popup.page().catch(() => null);
        if (popupPage) await popupPage.close().catch(() => {});
        await sleep(300);
      }
    }

    const failures = results.filter((r) => !r.pass);
    console.log(
      failures.length === 0
        ? `${slug}: ALL ${results.length} LINK(S) PASS`
        : `${slug}: ${failures.length} OF ${results.length} LINK(S) FAILED`
    );
    await browser.close();
    process.exit(failures.length === 0 ? 0 : 2);
  } catch (error) {
    console.error("ERROR:", error.message);
    await browser.close().catch(() => {});
    process.exit(1);
  }
})();
