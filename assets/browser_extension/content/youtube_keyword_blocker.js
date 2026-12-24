/**
 * youtube_keyword_blocker.js — YouTube video card overlay & click blocker.
 *
 * Reads `dwRuleCache.blocked_keywords` (synced from Digital Wellbeing's
 * ContentGuard blocklist) and overlays matching YouTube video cards so they
 * cannot be clicked.
 */
(function () {
  "use strict";

  let keywordConfigs = [];
  let observer = null;
  let scanTimer = null;
  let bodyClickBound = false;
  const blockedVideoMap = new Map(); // videoId -> matched keyword

  const VIDEO_ITEM_SELECTORS = [
    "ytd-rich-item-renderer",
    "ytd-video-renderer",
    "ytd-compact-video-renderer",
    "ytd-grid-video-renderer",
    "ytd-compact-radio-renderer",
    "ytd-rich-section-renderer",
    "ytd-playlist-panel-video-renderer",
    "ytd-reel-video-renderer",
    "ytd-reel-shelf-renderer",
    "ytd-backstage-post-thread-renderer",
    "ytd-post-renderer",
    ".ytGridShelfViewModelGridShelfItem",
    "ytm-shorts-lockup-view-model",
    "ytm-shorts-lockup-view-model-v2",
    "yt-lockup-view-model",
  ].join(", ");

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function normalizeText(str) {
    return String(str || "")
      .toLowerCase()
      .normalize("NFKD")
      .replace(/[\u0300-\u036f]/g, "")
      .replace(/[^a-z0-9]+/g, " ")
      .replace(/\s+/g, " ")
      .trim();
  }

  function escapeRegex(str) {
    return str.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  }

  function compileKeywordConfigs(list) {
    const arr = Array.isArray(list) ? list : [];
    return arr
      .map((k) => String(k || "").trim())
      .filter((k) => k.length > 0)
      .map((k) => {
        const normalized = normalizeText(k);
        const parts = normalized.split(" ").filter(Boolean);
        if (!parts.length) return null;
        const pattern = parts.map(escapeRegex).join("\\s+");
        return {
          raw: k,
          regex: new RegExp(pattern, "i"),
        };
      })
      .filter(Boolean);
  }

  function findMatchedKeyword(text, configs) {
    const normalized = normalizeText(text);
    if (!normalized) return "";
    for (const cfg of configs) {
      if (cfg.regex.test(normalized)) {
        return cfg.raw;
      }
    }
    return "";
  }

  function getVideoIdFromHref(href) {
    if (!href) return "";
    try {
      const url = new URL(href, window.location.origin);
      const v = url.searchParams.get("v");
      if (v) return v;
      const m = (url.pathname || "").match(/\/shorts\/([a-zA-Z0-9_-]{6,})/);
      if (m && m[1]) return m[1];
      return "";
    } catch {
      return "";
    }
  }

  function getItemVideoId(item) {
    const a = item.querySelector('a[href*="watch?v="], a[href*="/shorts/"]');
    return getVideoIdFromHref(a ? a.href : "");
  }

  function extractHashtags(item) {
    const tags = [];
    item.querySelectorAll('a[href*="/hashtag/"]').forEach((a) => {
      const t = (a.textContent || "").trim();
      if (t) tags.push(t);
    });
    return tags.join(" ");
  }

  function getItemSearchableText(item) {
    const title =
      (item.querySelector("#video-title") && item.querySelector("#video-title").textContent) ||
      (item.querySelector("a#video-title") && item.querySelector("a#video-title").textContent) ||
      (item.querySelector("h3 a") && item.querySelector("h3 a").textContent) ||
      "";
    const channel =
      (item.querySelector("#channel-name") && item.querySelector("#channel-name").textContent) ||
      (item.querySelector("ytd-channel-name") && item.querySelector("ytd-channel-name").textContent) ||
      "";
    const aria = Array.from(item.querySelectorAll("a[aria-label]"))
      .map((a) => a.getAttribute("aria-label") || "")
      .join(" ");
    const tags = extractHashtags(item);
    const allText = item.textContent || "";
    return `${title} ${channel} ${aria} ${tags} ${allText}`;
  }

  function ensureOverlayCSS() {
    if (document.getElementById("dw-yt-keyword-overlay-css")) return;
    const style = document.createElement("style");
    style.id = "dw-yt-keyword-overlay-css";
    style.textContent = `
      .dw-blocked-item {
        position: relative !important;
      }
      .dw-focus-overlay {
        position: absolute;
        inset: 0;
        z-index: 2147483646;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: rgba(18, 18, 20, 0.86);
        backdrop-filter: blur(14px) saturate(140%);
        -webkit-backdrop-filter: blur(14px) saturate(140%);
        cursor: not-allowed;
        user-select: none;
      }
      .dw-focus-overlay .dw-label {
        width: min(92%, 340px);
        text-align: center;
        padding: 12px 14px;
        border: 1px solid rgba(255, 255, 255, 0.14);
        border-radius: 12px;
        background: rgba(28, 28, 30, 0.92);
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.45);
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      }
      .dw-focus-overlay .dw-kicker {
        font-size: 11px;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: rgba(235, 235, 245, 0.55);
        margin-bottom: 6px;
        font-weight: 700;
      }
      .dw-focus-overlay .dw-topic {
        display: inline-block;
        margin-bottom: 8px;
        padding: 4px 10px;
        border-radius: 999px;
        background: rgba(10, 132, 255, 0.16);
        border: 1px solid rgba(10, 132, 255, 0.35);
        font-size: 13px;
        font-weight: 700;
        color: #0a84ff;
      }
      .dw-focus-overlay .dw-title {
        font-size: 16px;
        font-weight: 700;
        line-height: 1.25;
        margin-bottom: 4px;
        color: #ffffff;
      }
      .dw-focus-overlay .dw-sub {
        font-size: 12px;
        line-height: 1.35;
        color: rgba(235, 235, 245, 0.65);
      }
    `;
    (document.head || document.documentElement).appendChild(style);
  }

  function overlayItem(item, matchedKeyword) {
    ensureOverlayCSS();
    const target = item.querySelector("#dismissible") || item;
    if (target.querySelector(".dw-focus-overlay")) return;

    const style = getComputedStyle(target);
    if (style.position === "static") {
      target.style.position = "relative";
    }

    const overlay = document.createElement("div");
    overlay.className = "dw-focus-overlay";
    overlay.innerHTML = `
      <div class="dw-label">
        <div class="dw-kicker">Digital Wellbeing</div>
        <div class="dw-topic">${escapeHtml(matchedKeyword)}</div>
        <div class="dw-title">Content Blocked</div>
        <div class="dw-sub">Blocked by your Content Guard blocklist.</div>
      </div>
    `;
    target.appendChild(overlay);
    item.classList.add("dw-blocked-item");

    if (!item.dataset.dwClickGuard) {
      item.dataset.dwClickGuard = "1";
      item.addEventListener(
        "click",
        (e) => {
          if (item.classList.contains("dw-blocked-item")) {
            e.preventDefault();
            e.stopPropagation();
          }
        },
        true
      );
    }
  }

  function removeOverlay(item) {
    const overlay = item.querySelector(".dw-focus-overlay");
    if (overlay) overlay.remove();
    item.classList.remove("dw-blocked-item");
  }

  function ensureBodyClickGuard() {
    if (bodyClickBound) return;
    bodyClickBound = true;
    document.addEventListener(
      "click",
      (e) => {
        if (!keywordConfigs.length) return;
        const link = e.target && e.target.closest ? e.target.closest("a[href]") : null;
        if (!link) return;
        const videoId = getVideoIdFromHref(link.href);
        const text = `${link.textContent || ""} ${link.getAttribute("aria-label") || ""}`;
        const matched =
          (videoId && blockedVideoMap.get(videoId)) ||
          findMatchedKeyword(text, keywordConfigs);
        if (matched) {
          e.preventDefault();
          e.stopPropagation();
        }
      },
      true
    );
  }

  function scanFeed() {
    const items = document.querySelectorAll(VIDEO_ITEM_SELECTORS);
    if (!keywordConfigs.length) {
      items.forEach(removeOverlay);
      blockedVideoMap.clear();
      return;
    }

    items.forEach((item) => {
      const text = getItemSearchableText(item);
      const matched = findMatchedKeyword(text, keywordConfigs);
      const videoId = getItemVideoId(item);
      if (matched) {
        if (videoId) blockedVideoMap.set(videoId, matched);
        overlayItem(item, matched);
      } else {
        removeOverlay(item);
      }
    });
  }

  function scheduleScan() {
    if (scanTimer) return;
    scanTimer = setTimeout(() => {
      scanTimer = null;
      scanFeed();
    }, 150);
  }

  function startObserver() {
    if (observer || !document.documentElement) return;
    observer = new MutationObserver(() => {
      if (keywordConfigs.length) scheduleScan();
    });
    observer.observe(document.documentElement, {
      childList: true,
      subtree: true,
    });
  }

  function applyFromStorage() {
    chrome.storage.local.get(["dwEnabled", "dwRuleCache"], (res) => {
      const enabled = res.dwEnabled !== false;
      const cache = res.dwRuleCache || {};
      const guardEnabled = Boolean(cache.content_guard_enabled);
      const keywords = Array.isArray(cache.blocked_keywords) ? cache.blocked_keywords : [];

      if (!enabled || !guardEnabled || !keywords.length) {
        keywordConfigs = [];
      } else {
        keywordConfigs = compileKeywordConfigs(keywords);
      }

      ensureBodyClickGuard();
      startObserver();
      scanFeed();
    });
  }

  applyFromStorage();

  chrome.storage.onChanged.addListener((changes, area) => {
    if (area === "local" && (changes.dwEnabled || changes.dwRuleCache)) {
      applyFromStorage();
    }
  });

  window.addEventListener("yt-navigate-finish", scheduleScan);
})();
