import assert from "node:assert/strict";
import { access, readFile } from "node:fs/promises";
import test from "node:test";

test("built site contains the market-maker landing page", async () => {
  const [page, layout] = await Promise.all([
    readFile(new URL("../app/page.tsx", import.meta.url), "utf8"),
    readFile(new URL("../app/layout.tsx", import.meta.url), "utf8"),
  ]);
  await access(new URL("../dist/server/index.js", import.meta.url));
  assert.match(page, /Adversarial[\s\S]*Market Maker/i);
  assert.match(page, /Make the market/i);
  assert.match(page, /194\.11/);
  assert.match(page, /bootstrap/i);
  assert.match(page, /Technical defense/i);
  assert.doesNotMatch(page + layout, /Your site is taking shape|codex-preview|react-loading-skeleton/i);
});

test("source keeps the requested beige palette and project links", async () => {
  const [css, page] = await Promise.all([
    readFile(new URL("../app/globals.css", import.meta.url), "utf8"),
    readFile(new URL("../app/page.tsx", import.meta.url), "utf8"),
  ]);
  assert.match(css, /--paper:[ \t]*#f2ebdf/);
  assert.match(css, /--cream:[ \t]*#fbf8f2/);
  assert.match(page, /github\.com\/Pranith-Kantamneni/);
  assert.match(page, /href="#evidence"/);
});
