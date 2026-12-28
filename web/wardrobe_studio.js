import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

const STYLE_ID = "wardrobe-studio-v2-styles";

function ensureStyles() {
  const old = document.getElementById("wardrobe-studio-v1-styles");
  if (old) old.remove();
  if (document.getElementById(STYLE_ID)) return;
  const style = document.createElement("style");
  style.id = STYLE_ID;
  style.textContent = `
    @keyframes ws-sheet-in {
      from { opacity: 0; transform: translateY(8px) scale(0.985); }
      to { opacity: 1; transform: translateY(0) scale(1); }
    }
    .ws-root {
      position: relative;
      box-sizing: border-box;
      width: 100%;
      display: flex;
      flex-direction: column;
      gap: 6px;
      padding: 8px;
      background: #14171e;
      color: #e6e9f0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      font-size: 12px;
      border-radius: 8px;
      user-select: none;
      overflow: hidden;
    }
    .ws-root * { box-sizing: border-box; }
    .ws-topbar {
      display: flex;
      align-items: center;
      gap: 4px;
      flex-shrink: 0;
    }
    .ws-mode-switch {
      display: flex;
      flex: 1;
      background: #0d0f14;
      border-radius: 6px;
      padding: 2px;
      border: 1px solid #262c38;
      min-width: 0;
    }
    .ws-mode-btn {
      flex: 1;
      border: none;
      background: transparent;
      color: #939eb3;
      padding: 5px 8px;
      border-radius: 4px;
      cursor: pointer;
      font-weight: 600;
      font-size: 11px;
      transition: all 0.14s;
      white-space: nowrap;
    }
    .ws-mode-btn.active {
      background: #ec4899;
      color: #ffffff;
    }
    .ws-mode-btn.men-active {
      background: #3b82f6;
      color: #ffffff;
    }
    .ws-btn {
      border: 1px solid #2c3342;
      background: #1d222d;
      color: #d7deeb;
      border-radius: 5px;
      padding: 4px 7px;
      cursor: pointer;
      font-size: 11px;
      font-weight: 600;
      line-height: 1.25;
      white-space: nowrap;
      transition: all 0.12s;
      display: inline-flex;
      align-items: center;
      gap: 4px;
    }
    .ws-btn:hover { background: #2a3142; color: #fff; border-color: #465066; }
    .ws-btn:disabled { opacity: 0.45; cursor: default; }
    .ws-btn.accent {
      background: #3d1d34;
      border-color: #ec4899;
      color: #fbcfe8;
    }
    .ws-btn.accent:hover { background: #ec4899; color: #fff; }
    .ws-btn.danger {
      background: #421d26;
      border-color: #ef4444;
      color: #fecaca;
    }
    .ws-btn.danger:hover { background: #dc2626; color: #fff; }
    .ws-btn.active-toggle {
      background: #2b354b;
      border-color: #60a5fa;
      color: #dbeafe;
    }
    .ws-btn-badge {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-width: 15px;
      height: 15px;
      padding: 0 4px;
      border-radius: 8px;
      background: #ec4899;
      color: #fff;
      font-size: 9.5px;
      font-weight: 700;
    }
    /* SETTINGS DRAWER */
    .ws-settings {
      display: none;
      flex-direction: column;
      gap: 6px;
      padding: 8px;
      background: #10131a;
      border: 1px solid #354159;
      border-radius: 6px;
      flex-shrink: 0;
    }
    .ws-settings.open { display: flex; }
    .ws-set-title {
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 11px;
      font-weight: 700;
      color: #93c5fd;
    }
    .ws-set-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 5px;
    }
    .ws-set-field {
      display: flex;
      flex-direction: column;
      gap: 2px;
      min-width: 0;
      overflow: hidden;
    }
    .ws-set-field.full { grid-column: 1 / -1; }
    .ws-set-label {
      font-size: 10px;
      color: #8c96aa;
      font-weight: 600;
    }
    .ws-set-row5 {
      display: grid;
      grid-template-columns: 0.9fr 0.8fr 0.8fr 1.2fr 1.2fr;
      gap: 5px;
    }
    .ws-set-actions {
      display: flex;
      gap: 5px;
      align-items: center;
      padding-top: 4px;
      border-top: 1px solid #222a3a;
    }
    .ws-tabs-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
      border-bottom: 1px solid #252b38;
      padding-bottom: 5px;
      flex-shrink: 0;
      flex-wrap: wrap;
    }
    .ws-tabs {
      display: flex;
      gap: 4px;
      flex-wrap: wrap;
      align-items: center;
    }
    .ws-tab {
      border: 1px solid #282e3b;
      background: #1b202a;
      color: #9ba5b8;
      border-radius: 5px;
      padding: 4px 8px;
      cursor: pointer;
      font-size: 11px;
      font-weight: 600;
      display: inline-flex;
      align-items: center;
      gap: 4px;
    }
    .ws-tab.active {
      background: #2f374a;
      border-color: #ec4899;
      color: #ffffff;
    }
    .ws-dot {
      display: inline-block;
      min-width: 14px;
      height: 14px;
      line-height: 14px;
      text-align: center;
      border-radius: 7px;
      background: #ec4899;
      color: #fff;
      font-size: 9px;
      padding: 0 3px;
    }
    /* SLEEK MATERIAL + COLOR TRIGGER BAR */
    .ws-style-bar {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 6px;
      flex-shrink: 0;
    }
    .ws-picker-trigger {
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 4px 8px 4px 5px;
      background: #10131a;
      border: 1px solid #262d3c;
      border-radius: 7px;
      cursor: pointer;
      color: #e2e8f0;
      min-width: 0;
      text-align: left;
      transition: border-color 0.14s, background 0.14s;
    }
    .ws-picker-trigger:hover {
      border-color: #4b556b;
      background: #171c26;
    }
    .ws-picker-trigger.has-value {
      border-color: #ec4899;
      background: #221524;
    }
    .ws-trigger-thumb {
      width: 26px;
      height: 26px;
      border-radius: 5px;
      overflow: hidden;
      flex: 0 0 26px;
      border: 1px solid #353d4f;
      background: #1a1f2b;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 12px;
      color: #7d879c;
    }
    .ws-trigger-thumb img {
      width: 100%;
      height: 100%;
      object-fit: cover;
      display: block;
    }
    .ws-trigger-meta {
      display: flex;
      flex-direction: column;
      min-width: 0;
      flex: 1;
      line-height: 1.15;
    }
    .ws-trigger-kicker {
      font-size: 9px;
      font-weight: 700;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      color: #7c879e;
    }
    .ws-trigger-val {
      font-size: 11.5px;
      font-weight: 600;
      color: #eef2f8;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .ws-trigger-clear {
      border: none;
      background: rgba(255, 255, 255, 0.08);
      color: #f9a8d4;
      width: 18px;
      height: 18px;
      border-radius: 4px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      font-size: 12px;
      font-weight: 700;
      flex-shrink: 0;
    }
    .ws-trigger-clear:hover {
      background: #ec4899;
      color: #fff;
    }
    .ws-trigger-caret {
      color: #7c879e;
      font-size: 10px;
      flex-shrink: 0;
    }
    .ws-select, .ws-input {
      flex: 1;
      min-width: 0;
      background: #1a1f29;
      color: #e4e8f0;
      border: 1px solid #2e3545;
      border-radius: 5px;
      padding: 4px 7px;
      font-size: 11px;
      outline: none;
    }
    .ws-select:focus, .ws-input:focus { border-color: #ec4899; }
    .ws-select.styled-active {
      border-color: #ec4899;
      background: #2a1929;
      color: #fff;
    }
    .ws-subcats {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
      flex-shrink: 0;
    }
    .ws-subcat {
      border: 1px solid #272d3a;
      background: #171b24;
      color: #9ba5b8;
      border-radius: 12px;
      padding: 3px 9px;
      cursor: pointer;
      font-size: 10.5px;
      font-weight: 600;
    }
    .ws-subcat.active {
      background: #47203a;
      border-color: #ec4899;
      color: #ffe4f3;
    }
    .ws-progress {
      display: none;
      align-items: center;
      gap: 8px;
      padding: 5px 8px;
      background: #221626;
      border: 1px solid #ec4899;
      border-radius: 6px;
      font-size: 11px;
      color: #fbcfe8;
      flex-shrink: 0;
    }
    .ws-progress.visible { display: flex; }
    .ws-onboard {
      display: none;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding: 6px 8px;
      background: #172033;
      border: 1px solid #3b82f6;
      border-radius: 6px;
      font-size: 11px;
      color: #dbeafe;
      flex-shrink: 0;
    }
    .ws-onboard.visible { display: flex; }
    .ws-onboard-actions { display: flex; gap: 4px; flex-shrink: 0; }
    .ws-prog-bar-wrap {
      flex: 1;
      height: 6px;
      background: #12151c;
      border-radius: 3px;
      overflow: hidden;
    }
    .ws-prog-bar {
      height: 100%;
      background: #ec4899;
      width: 0%;
      transition: width 0.25s;
    }
    /* ISOLATED SCROLL CONTAINER */
    .ws-scroll {
      flex: 1 1 0;
      min-height: 0;
      overflow-y: auto;
      overflow-x: hidden;
      overscroll-behavior: contain;
      padding: 6px;
      background: #0d0f14;
      border: 1px solid #232833;
      border-radius: 6px;
      scrollbar-width: thin;
      scrollbar-color: #4b5568 #0d0f14;
    }
    .ws-scroll::-webkit-scrollbar, .ws-sheet-body::-webkit-scrollbar { width: 8px; }
    .ws-scroll::-webkit-scrollbar-track, .ws-sheet-body::-webkit-scrollbar-track { background: #0d0f14; border-radius: 4px; }
    .ws-scroll::-webkit-scrollbar-thumb, .ws-sheet-body::-webkit-scrollbar-thumb { background: #3d4556; border-radius: 4px; }
    .ws-scroll::-webkit-scrollbar-thumb:hover, .ws-sheet-body::-webkit-scrollbar-thumb:hover { background: #ec4899; }
    /* CARD GRID */
    .ws-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(112px, 1fr));
      gap: 7px;
    }
    .ws-card {
      position: relative;
      display: flex;
      flex-direction: column;
      background: #171b23;
      border: 1.5px solid #242a36;
      border-radius: 7px;
      overflow: hidden;
      cursor: pointer;
      padding: 0;
      text-align: left;
      transition: border-color 0.12s, background 0.12s;
    }
    .ws-card:hover { border-color: #5b657a; background: #1f2430; }
    .ws-card.selected {
      border-color: #ec4899;
      background: #36192c;
      box-shadow: 0 0 0 1px #ec4899 inset;
    }
    .ws-card-thumb {
      width: 100%;
      aspect-ratio: 1 / 1;
      background: #101218;
      display: flex;
      align-items: center;
      justify-content: center;
      overflow: hidden;
      position: relative;
    }
    .ws-card-thumb img {
      width: 100%;
      height: 100%;
      object-fit: cover;
      display: block;
    }
    .ws-card-placeholder {
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 4px;
      color: #5c6578;
      font-size: 10px;
      padding: 6px;
      text-align: center;
    }
    .ws-card-check {
      position: absolute;
      top: 5px;
      right: 5px;
      width: 18px;
      height: 18px;
      border-radius: 50%;
      background: #ec4899;
      color: #fff;
      font-size: 11px;
      font-weight: 800;
      display: none;
      align-items: center;
      justify-content: center;
      box-shadow: 0 1px 4px rgba(0, 0, 0, 0.6);
    }
    .ws-card.selected .ws-card-check { display: flex; }
    .ws-card-regen {
      position: absolute;
      top: 5px;
      left: 5px;
      width: 20px;
      height: 20px;
      border-radius: 5px;
      background: rgba(15, 17, 23, 0.85);
      border: 1px solid #3c4354;
      color: #dbe2f0;
      font-size: 10px;
      display: none;
      align-items: center;
      justify-content: center;
      cursor: pointer;
    }
    .ws-card:hover .ws-card-regen { display: flex; }
    .ws-card-regen:hover { background: #ec4899; border-color: #ec4899; color: #fff; }
    .ws-card-label {
      padding: 5px 6px;
      font-size: 11px;
      font-weight: 600;
      line-height: 1.25;
      color: #e5e8f0;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
      min-height: 28px;
    }
    /* LIST VIEW */
    .ws-list {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
      gap: 4px;
    }
    .ws-row-item {
      text-align: left;
      border: 1px solid #222733;
      background: #171b23;
      color: #dfe4ee;
      border-radius: 5px;
      padding: 6px 8px;
      font-size: 11px;
      font-weight: 600;
      cursor: pointer;
    }
    .ws-row-item:hover { background: #232936; border-color: #4b5568; }
    .ws-row-item.selected { background: #3d1c30; border-color: #ec4899; color: #fff; }
    /* FIT CHECK CARD (DISMISSIBLE) */
    .ws-insights {
      display: none;
      padding: 7px 9px;
      background: #111622;
      border: 1px solid #2e3b52;
      border-radius: 6px;
      font-size: 11px;
      flex-shrink: 0;
    }
    .ws-insights.visible { display: block; }
    .ws-insight-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      color: #e2e8f0;
      font-weight: 700;
    }
    .ws-score-pill {
      padding: 1px 7px;
      border-radius: 10px;
      font-size: 10.5px;
      font-weight: 800;
    }
    .ws-score-pill.good { background: #143326; color: #86efac; border: 1px solid #22c55e; }
    .ws-score-pill.mid { background: #3b2a14; color: #fcd34d; border: 1px solid #f59e0b; }
    .ws-score-pill.low { background: #3b1720; color: #fca5a5; border: 1px solid #ef4444; }
    .ws-insight-item { margin-top: 4px; color: #cbd5e1; line-height: 1.35; }
    .ws-insight-item.warning { color: #fcd34d; }
    .ws-insight-item.tip { color: #86efac; }
    .ws-error { color: #fecaca; background: #3b1720; border: 1px solid #ef4444; border-radius: 6px; padding: 7px 8px; }
    /* SUMMARY */
    .ws-summary {
      flex-shrink: 0;
      display: flex;
      flex-direction: column;
      gap: 5px;
      padding: 6px;
      background: #101319;
      border: 1px solid #262b36;
      border-radius: 6px;
      max-height: 132px;
      overflow-y: auto;
    }
    .ws-bottom-row { display: flex; gap: 5px; }
    .ws-chips { display: flex; flex-wrap: wrap; gap: 4px; }
    .ws-chip {
      display: inline-flex;
      align-items: center;
      gap: 5px;
      background: #232937;
      border: 1px solid #353e52;
      border-radius: 11px;
      padding: 2px 7px;
      font-size: 10.5px;
      color: #e5e9f2;
      max-width: 100%;
    }
    .ws-chip-txt {
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      max-width: 240px;
    }
    .ws-chip-x {
      cursor: pointer;
      color: #f472b6;
      font-weight: 700;
      border: none;
      background: transparent;
      padding: 0;
      font-size: 11px;
    }
    .ws-muted { color: #6e788d; font-size: 11px; padding: 10px 4px; text-align: center; }

    /* IN-NODE FLOATING POPOVER / SHEET OVERLAY (100% immune to ComfyUI canvas transforms!) */
    .ws-overlay {
      position: absolute;
      inset: 0;
      z-index: 60;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 12px;
      background: rgba(7, 9, 14, 0.78);
      backdrop-filter: blur(4px);
    }
    .ws-sheet {
      width: 100%;
      max-width: 580px;
      max-height: 100%;
      display: flex;
      flex-direction: column;
      background: #141822;
      border: 1px solid #3b465e;
      border-radius: 10px;
      box-shadow: 0 22px 60px rgba(0, 0, 0, 0.72);
      overflow: hidden;
      animation: ws-sheet-in 0.14s ease-out;
    }
    .ws-sheet-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding: 9px 11px;
      background: #10131b;
      border-bottom: 1px solid #252c3b;
      flex-shrink: 0;
    }
    .ws-sheet-title {
      font-size: 12.5px;
      font-weight: 700;
      color: #f1f5f9;
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .ws-sheet-sub {
      font-size: 10.5px;
      font-weight: 600;
      color: #8b96ad;
      background: #1b2130;
      border: 1px solid #2c3549;
      padding: 1px 6px;
      border-radius: 10px;
    }
    .ws-sheet-tools {
      display: flex;
      align-items: center;
      gap: 6px;
      padding: 7px 11px;
      background: #121620;
      border-bottom: 1px solid #222836;
      flex-shrink: 0;
    }
    .ws-sheet-body {
      flex: 1 1 auto;
      min-height: 0;
      overflow-y: auto;
      overscroll-behavior: contain;
      padding: 10px;
    }
    .ws-sheet-foot {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
      padding: 8px 11px;
      background: #10131b;
      border-top: 1px solid #252c3b;
      flex-shrink: 0;
    }
    /* MATERIAL PHOTO SWATCH GRID */
    .ws-mat-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(108px, 1fr));
      gap: 8px;
    }
    .ws-mat-card {
      position: relative;
      display: flex;
      flex-direction: column;
      background: #191e29;
      border: 1.5px solid #272f40;
      border-radius: 8px;
      overflow: hidden;
      cursor: pointer;
      padding: 0;
      text-align: left;
      transition: transform 0.1s, border-color 0.12s, background 0.12s;
    }
    .ws-mat-card:hover {
      border-color: #6b768f;
      background: #212836;
      transform: translateY(-1px);
    }
    .ws-mat-card.selected {
      border-color: #ec4899;
      background: #33182b;
      box-shadow: 0 0 0 1px #ec4899 inset;
    }
    .ws-mat-card.default-tile .ws-card-thumb {
      background: repeating-linear-gradient(135deg, #141822 0 7px, #1c2230 7px 14px);
    }
    .ws-mat-card .ws-card-label {
      min-height: 24px;
      -webkit-line-clamp: 1;
      padding: 5px 6px;
      text-align: center;
    }
    /* COLOR PALETTE GRID */
    .ws-col-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(112px, 1fr));
      gap: 7px;
    }
    .ws-col-card {
      position: relative;
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 6px 8px;
      background: #191e29;
      border: 1.5px solid #272f40;
      border-radius: 7px;
      cursor: pointer;
      color: #e6eaf2;
      text-align: left;
      transition: transform 0.1s, border-color 0.12s, background 0.12s;
    }
    .ws-col-card:hover {
      border-color: #6b768f;
      background: #222938;
      transform: translateY(-1px);
    }
    .ws-col-card.selected {
      border-color: #ec4899;
      background: #33182b;
      box-shadow: 0 0 0 1px #ec4899 inset;
    }
    .ws-col-dot {
      width: 24px;
      height: 24px;
      border-radius: 6px;
      flex: 0 0 24px;
      border: 1px solid rgba(255, 255, 255, 0.22);
      box-shadow: inset 0 1px 2px rgba(255, 255, 255, 0.18), 0 1px 3px rgba(0, 0, 0, 0.45);
    }
    .ws-col-name {
      font-size: 11px;
      font-weight: 600;
      line-height: 1.2;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    /* PRESET & HISTORY ROWS */
    .ws-preset-list {
      display: flex;
      flex-direction: column;
      gap: 6px;
    }
    .ws-preset-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding: 8px 10px;
      background: #191e29;
      border: 1px solid #283042;
      border-radius: 7px;
    }
    .ws-preset-row:hover { border-color: #4b5770; }
    .ws-preset-info {
      display: flex;
      flex-direction: column;
      gap: 3px;
      min-width: 0;
      flex: 1;
    }
    .ws-preset-top {
      display: flex;
      align-items: center;
      gap: 5px;
      flex-wrap: wrap;
    }
    .ws-preset-name {
      font-size: 12px;
      font-weight: 700;
      color: #f1f5f9;
    }
    .ws-mini-tag {
      font-size: 9.5px;
      font-weight: 700;
      padding: 1px 5px;
      border-radius: 4px;
      text-transform: uppercase;
      background: #252d3e;
      color: #a9b4c9;
    }
    .ws-mini-tag.women { background: #3d1d34; color: #f9a8d4; }
    .ws-mini-tag.men { background: #1c2e4a; color: #93c5fd; }
    .ws-preset-summary {
      font-size: 10.5px;
      color: #93a0b8;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .ws-preset-acts {
      display: flex;
      align-items: center;
      gap: 4px;
      flex-shrink: 0;
    }
  `;
  document.head.appendChild(style);
}

const COLOR_CONFLICT_RE =
  /\b(matte|glossy|shiny|deep|dark|light|bright|pastel|soft|warm|rich|sleek|vibrant|metallic|dusty|muted|crisp|pure|vintage|faded|washed|pale|liquid|iridescent|sheer)?\s*-?\s*(black|white|ivory|cream|grey|gray|charcoal|heather-grey|beige|sand|camel|tan|brown|chocolate|espresso|navy|blue|cobalt|sky-blue|emerald|sage|olive|green|red|crimson|scarlet|burgundy|wine|terracotta|orange|pink|blush|hot-pink|lavender|plum|purple|gold|champagne|silver|yellow|mustard)\b/gi;

const MATERIAL_CONFLICT_RE =
  /\b(cotton|linen|denim|silk|satin|velvet|chiffon|wool|cashmere|cable-knit|ribbed knit|knit|faux-leather|patent-leather|patent leather|leather|suede|corduroy|tweed|lace|sequined|sequin|lame|velour|terrycloth|terry|taffeta|nylon|neoprene|fleece|mohair|jersey|poplin|flannel)\b/gi;

function cleanConflicts(text, hasColor, hasMaterial) {
  let s = text || "";
  if (hasColor) s = s.replace(COLOR_CONFLICT_RE, "");
  if (hasMaterial) s = s.replace(MATERIAL_CONFLICT_RE, "");
  return s
    .replace(/\s*,\s*,+/g, ", ")
    .replace(/\s{2,}/g, " ")
    .replace(/^[\s,-]+|[\s,-]+$/g, "");
}

function composeStyledPiece(rawText, colorVal, matVal) {
  const base = cleanConflicts(rawText, Boolean(colorVal), Boolean(matVal));
  const mods = [];
  if (colorVal) mods.push(colorVal);
  if (matVal) mods.push(matVal);
  if (!mods.length) return rawText;
  return `${mods.join(" ")} ${base}`.replace(/\s{2,}/g, " ").trim();
}

// Accurate, distinct swatches for all 24 curated colors (plus intelligent fallback for custom colors)
const EXACT_COLOR_CSS = {
  "matte black": "#15171c",
  "crisp pure white": "#f9fafb",
  "warm ivory cream": "#f4ecd8",
  "dark charcoal grey": "#373c46",
  "soft heather grey": "#9ca3af",
  "warm sand beige": "#d8c3a5",
  "rich camel tan": "#c18f59",
  "deep espresso brown": "#45291c",
  "deep midnight navy blue": "#172554",
  "vibrant cobalt blue": "#1d4ed8",
  "soft sky blue": "#7dd3fc",
  "deep emerald green": "#047857",
  "muted sage green": "#8fa892",
  "earthy olive green": "#556b2f",
  "rich crimson red": "#dc2626",
  "deep wine burgundy": "#6b1229",
  "warm terracotta orange": "#c85a32",
  "soft blush pastel pink": "#f5b8c8",
  "bold vibrant hot pink": "#ec4899",
  "soft pastel lavender": "#c4b5fd",
  "rich deep plum purple": "#581c87",
  "luminous champagne gold": "linear-gradient(135deg, #f3e0b5 0%, #d4af37 52%, #a67c1e 100%)",
  "sleek metallic silver": "linear-gradient(135deg, #f8fafc 0%, #cbd5e1 48%, #64748b 100%)",
  "warm sunny mustard yellow": "#d99b1e",
};

function swatchCssForColor(value) {
  const v = String(value || "").trim().toLowerCase();
  if (EXACT_COLOR_CSS[v]) return EXACT_COLOR_CSS[v];
  if (v.includes("black")) return "#15171c";
  if (v.includes("white")) return "#f9fafb";
  if (v.includes("ivory") || v.includes("cream")) return "#f4ecd8";
  if (v.includes("charcoal")) return "#373c46";
  if (v.includes("grey") || v.includes("gray")) return "#9ca3af";
  if (v.includes("beige") || v.includes("sand")) return "#d8c3a5";
  if (v.includes("camel") || v.includes("tan")) return "#c18f59";
  if (v.includes("brown") || v.includes("espresso")) return "#45291c";
  if (v.includes("navy")) return "#172554";
  if (v.includes("sky")) return "#7dd3fc";
  if (v.includes("blue") || v.includes("cobalt")) return "#1d4ed8";
  if (v.includes("sage")) return "#8fa892";
  if (v.includes("olive")) return "#556b2f";
  if (v.includes("emerald") || v.includes("green")) return "#047857";
  if (v.includes("burgundy") || v.includes("wine")) return "#6b1229";
  if (v.includes("red") || v.includes("crimson")) return "#dc2626";
  if (v.includes("terracotta") || v.includes("orange")) return "#c85a32";
  if (v.includes("blush")) return "#f5b8c8";
  if (v.includes("pink")) return "#ec4899";
  if (v.includes("lavender")) return "#c4b5fd";
  if (v.includes("plum") || v.includes("purple")) return "#581c87";
  if (v.includes("gold") || v.includes("champagne")) return "linear-gradient(135deg, #f3e0b5, #d4af37, #9a7018)";
  if (v.includes("silver")) return "linear-gradient(135deg, #f8fafc, #cbd5e1, #64748b)";
  if (v.includes("mustard") || v.includes("yellow")) return "#d99b1e";
  return "#64748b";
}

function formatRelativeTime(unixSec) {
  if (!unixSec) return "";
  const diff = Math.max(0, Math.floor(Date.now() / 1000) - Number(unixSec));
  if (diff < 60) return "Just now";
  if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
  return `${Math.floor(diff / 86400)}d ago`;
}

const CONDITION_PRESETS = [
  { id: "", label: "Condition: Default", prompt: "" },
  { id: "crisp", label: "Condition: Crisp & Tailored", prompt: "freshly pressed crisp tailored garment drape" },
  { id: "wrinkled", label: "Condition: Relaxed & Lived-In", prompt: "softly rumpled relaxed natural fabric folds" },
  { id: "rain", label: "Condition: Rain-Dampened", prompt: "lightly dampened by soft rain with subtle darkened fabric sheen" },
  { id: "wind", label: "Condition: Wind-Swept", prompt: "gently wind-swept flowing fabric catching a light breeze" },
  { id: "vintage", label: "Condition: Distressed Vintage", prompt: "softly worn vintage distressed texture with subtle natural fading" },
];

const STYLED_SLOTS = new Set(["outfit", "top", "outerwear", "bottom", "hosiery", "footwear"]);
const SLOT_TITLES = {
  outfit: "Full Outfit",
  top: "Top",
  outerwear: "Outerwear",
  bottom: "Bottom",
  hosiery: "Hosiery",
  footwear: "Footwear",
  accessories: "Accessories",
};

function attachIsolatedWheel(el) {
  el.addEventListener(
    "wheel",
    (e) => {
      e.preventDefault();
      e.stopPropagation();
      el.scrollTop += e.deltaY;
    },
    { passive: false }
  );
}

app.registerExtension({
  name: "ComfyUI.WardrobeStudio",
  async beforeRegisterNodeDef(nodeType, nodeData) {
    if (nodeData.name !== "WardrobeStudio") return;
    ensureStyles();

    const onNodeCreated = nodeType.prototype.onNodeCreated;
    nodeType.prototype.onNodeCreated = function () {
      const r = onNodeCreated ? onNodeCreated.apply(this, arguments) : undefined;
      const node = this;
      node.size = [660, 700];
      node.color = "#282034";
      node.bgcolor = "#181520";

      const textWidget = node.widgets?.find((w) => w.name === "wearing_text");
      if (textWidget) {
        textWidget.hidden = true;
        textWidget.computeSize = () => [0, -4];
        if (textWidget.inputEl) textWidget.inputEl.style.display = "none";
      }

      const defaultState = {
        gender: "women",
        mode: "full",
        viewMode: "grid",
        activeSlot: "outfit",
        activeFileBySlot: {},
        selected: {
          outfit: "",
          top: "",
          outerwear: "",
          bottom: "",
          hosiery: "",
          footwear: "",
          accessories: [],
        },
        slotStyle: {
          outfit: { material: "", color: "" },
          top: { material: "", color: "" },
          outerwear: { material: "", color: "" },
          bottom: { material: "", color: "" },
          hosiery: { material: "", color: "" },
          footwear: { material: "", color: "" },
        },
        condition: "",
        customExtra: "",
      };

      node.properties = node.properties || {};
      const state = Object.assign(structuredClone(defaultState), node.properties._ws_state || {});
      state.selected = Object.assign(structuredClone(defaultState.selected), state.selected || {});
      state.slotStyle = Object.assign(structuredClone(defaultState.slotStyle), state.slotStyle || {});
      for (const s of STYLED_SLOTS) {
        state.slotStyle[s] = Object.assign({ material: "", color: "" }, state.slotStyle[s] || {});
      }
      if (!Array.isArray(state.selected.accessories)) state.selected.accessories = [];
      node.properties._ws_state = state;

      let catalog = null;
      let modelInfo = null;
      let catalogError = "";
      let searchQuery = "";
      let pollTimer = null;
      let lastSeenSeq = -1;
      let settingsOpen = false;
      let onboardDismissed = false;
      let historyTimer = null;
      let presetCount = 0;
      let activeOverlayCleanup = null;

      const root = document.createElement("div");
      root.className = "ws-root";

      const syncRootHeight = () => {
        const h = Math.max(400, Math.floor((node.size?.[1] || 700) - 46));
        root.style.height = `${h}px`;
      };
      syncRootHeight();

      root.addEventListener("pointerdown", (e) => e.stopPropagation());
      root.addEventListener("wheel", (e) => e.stopPropagation(), { passive: true });

      // --- GENDER BAR (TOP-MOST ROW: Women | Men) ---
      const genderBar = document.createElement("div");
      genderBar.className = "ws-mode-switch";
      genderBar.style.flex = "none";
      const btnWomen = document.createElement("button");
      btnWomen.className = "ws-mode-btn";
      btnWomen.textContent = "Women";
      const btnMen = document.createElement("button");
      btnMen.className = "ws-mode-btn";
      btnMen.textContent = "Men";
      genderBar.append(btnWomen, btnMen);

      // --- TOP BAR (Mode + Unified Studio Actions — zero 3rd-row clutter!) ---
      const topbar = document.createElement("div");
      topbar.className = "ws-topbar";

      const modeSwitch = document.createElement("div");
      modeSwitch.className = "ws-mode-switch";
      const btnFull = document.createElement("button");
      btnFull.className = "ws-mode-btn";
      btnFull.textContent = "Full Outfit";
      const btnSplit = document.createElement("button");
      btnSplit.className = "ws-mode-btn";
      btnSplit.textContent = "Mix & Match";
      modeSwitch.append(btnFull, btnSplit);

      const btnView = document.createElement("button");
      btnView.className = "ws-btn";
      btnView.title = "Toggle Card Grid / Compact List";

      const btnPresets = document.createElement("button");
      btnPresets.className = "ws-btn";
      btnPresets.title = "Saved Outfit Presets, Recent History & JSON Import/Export";

      const btnInsights = document.createElement("button");
      btnInsights.className = "ws-btn";
      btnInsights.title = "Check outfit completeness, dress code & palette balance";
      btnInsights.textContent = "✦ Fit";

      const btnSettings = document.createElement("button");
      btnSettings.className = "ws-btn";
      btnSettings.title = "Card Thumbnail Generator Settings (for missing/custom WebP preview cards)";
      btnSettings.textContent = "⚙ Thumbs";

      const btnRand = document.createElement("button");
      btnRand.className = "ws-btn";
      btnRand.title = "Pick random item in current tab";
      btnRand.textContent = "🎲";

      const btnClear = document.createElement("button");
      btnClear.className = "ws-btn";
      btnClear.title = "Clear all selections";
      btnClear.textContent = "✕";

      const btnReload = document.createElement("button");
      btnReload.className = "ws-btn";
      btnReload.title = "Reload .txt files from disk";
      btnReload.textContent = "↻";

      topbar.append(modeSwitch, btnView, btnPresets, btnInsights, btnSettings, btnRand, btnClear, btnReload);

      // --- GENERATOR SETTINGS DRAWER ---
      const settingsEl = document.createElement("div");
      settingsEl.className = "ws-settings";

      const setHeader = document.createElement("div");
      setHeader.className = "ws-set-title";
      setHeader.innerHTML = `<span>Card Preview Generator <span style="color:#7e8aa0;font-weight:400">(for WebP thumbnails only)</span></span>`;
      const btnSaveSet = document.createElement("button");
      btnSaveSet.className = "ws-btn accent";
      btnSaveSet.textContent = "Save";
      setHeader.append(btnSaveSet);

      const setGrid = document.createElement("div");
      setGrid.className = "ws-set-grid";

      const mkField = (labelTxt, inputEl, full = false) => {
        const wrap = document.createElement("div");
        wrap.className = "ws-set-field" + (full ? " full" : "");
        const lb = document.createElement("span");
        lb.className = "ws-set-label";
        lb.textContent = labelTxt;
        wrap.append(lb, inputEl);
        return wrap;
      };

      const selPreset = document.createElement("select");
      selPreset.className = "ws-select";
      const selCkpt = document.createElement("select");
      selCkpt.className = "ws-select";
      const selUnet = document.createElement("select");
      selUnet.className = "ws-select";
      const selClip = document.createElement("select");
      selClip.className = "ws-select";
      const selVae = document.createElement("select");
      selVae.className = "ws-select";
      const selLora = document.createElement("select");
      selLora.className = "ws-select";
      const inpCustomJson = document.createElement("input");
      inpCustomJson.className = "ws-input";
      inpCustomJson.placeholder = "Absolute path to API workflow .json (with {{PROMPT}} and {{SEED}})";
      const vtonWorkflowList = document.createElement("datalist");
      vtonWorkflowList.id = `ws-vton-workflows-${Math.random().toString(36).slice(2, 8)}`;
      inpCustomJson.setAttribute("list", vtonWorkflowList.id);
      const inpPersonImage = document.createElement("input");
      inpPersonImage.className = "ws-input";
      inpPersonImage.placeholder = "ComfyUI input filename for person image";
      const inpGarmentImage = document.createElement("input");
      inpGarmentImage.className = "ws-input";
      inpGarmentImage.placeholder = "ComfyUI input filename for garment image";
      const inpMaskImage = document.createElement("input");
      inpMaskImage.className = "ws-input";
      inpMaskImage.placeholder = "Optional ComfyUI input filename for mask";

      const fPreset = mkField("Model Preset", selPreset, true);
      const fCkpt = mkField("Checkpoint", selCkpt, true);
      const fUnet = mkField("Diffusion Model (UNET)", selUnet);
      const fClip = mkField("Text Encoder (CLIP)", selClip);
      const fVae = mkField("VAE", selVae);
      const fLora = mkField("Turbo LoRA (optional)", selLora);
      const fCustomJson = mkField("Custom API Workflow JSON", inpCustomJson, true);
      const fPersonImage = mkField("VTON Person Image", inpPersonImage, true);
      const fGarmentImage = mkField("VTON Garment Image", inpGarmentImage, true);
      const fMaskImage = mkField("VTON Mask (optional)", inpMaskImage, true);

      setGrid.append(fPreset, fCkpt, fUnet, fClip, fVae, fLora, fCustomJson, fPersonImage, fGarmentImage, fMaskImage);

      const setRow5 = document.createElement("div");
      setRow5.className = "ws-set-row5";
      const inpWidth = document.createElement("input");
      inpWidth.type = "number";
      inpWidth.className = "ws-input";
      const inpSteps = document.createElement("input");
      inpSteps.type = "number";
      inpSteps.className = "ws-input";
      const inpCfg = document.createElement("input");
      inpCfg.type = "number";
      inpCfg.step = "0.1";
      inpCfg.className = "ws-input";

      const SAMPLERS = ["euler", "euler_ancestral", "dpmpp_2m", "dpmpp_2m_sde", "dpmpp_3m_sde", "er_sde", "uni_pc", "lcm", "res_multistep"];
      const SCHEDULERS = ["simple", "normal", "karras", "sgm_uniform", "beta", "ddim_uniform", "ideogram4"];
      const selSampler = document.createElement("select");
      selSampler.className = "ws-select";
      for (const sm of SAMPLERS) {
        const o = document.createElement("option");
        o.value = sm;
        o.textContent = sm;
        selSampler.append(o);
      }
      const selScheduler = document.createElement("select");
      selScheduler.className = "ws-select";
      for (const sc of SCHEDULERS) {
        const o = document.createElement("option");
        o.value = sc;
        o.textContent = sc;
        selScheduler.append(o);
      }

      setRow5.append(
        mkField("Size", inpWidth),
        mkField("Steps", inpSteps),
        mkField("CFG", inpCfg),
        mkField("Sampler", selSampler),
        mkField("Scheduler", selScheduler)
      );

      const setActions = document.createElement("div");
      setActions.className = "ws-set-actions";
      const btnSetGenMissing = document.createElement("button");
      btnSetGenMissing.className = "ws-btn accent";
      btnSetGenMissing.textContent = "✨ Generate Missing";
      const btnSetRegenTab = document.createElement("button");
      btnSetRegenTab.className = "ws-btn";
      btnSetRegenTab.textContent = "↻ Regenerate Current Tab";
      setActions.append(btnSetGenMissing, btnSetRegenTab);

      settingsEl.append(setHeader, setGrid, setRow5, setActions);

      // --- TABS + GENERATE BUTTONS ---
      const tabsRow = document.createElement("div");
      tabsRow.className = "ws-tabs-row";
      const tabsEl = document.createElement("div");
      tabsEl.className = "ws-tabs";
      const genBtnsEl = document.createElement("div");
      genBtnsEl.style.display = "flex";
      genBtnsEl.style.gap = "4px";

      const btnGenTab = document.createElement("button");
      btnGenTab.className = "ws-btn accent";
      btnGenTab.title = "Generate missing WebP previews for this category";

      const btnGenAll = document.createElement("button");
      btnGenAll.className = "ws-btn";
      btnGenAll.title = "Generate all missing WebP previews across every category";

      genBtnsEl.append(btnGenTab, btnGenAll);
      tabsRow.append(tabsEl, genBtnsEl);

      // --- ONBOARDING BANNER (when custom items lack previews) ---
      const onboardEl = document.createElement("div");
      onboardEl.className = "ws-onboard";
      const onboardTxt = document.createElement("span");
      onboardTxt.innerHTML = `<strong>Missing previews?</strong> Pick your model in <b>⚙ Thumbs</b>, then click <b>✨ Generate</b>.`;
      const onboardActs = document.createElement("div");
      onboardActs.className = "ws-onboard-actions";
      const btnObModel = document.createElement("button");
      btnObModel.className = "ws-btn";
      btnObModel.textContent = "⚙ Thumbs";
      const btnObGen = document.createElement("button");
      btnObGen.className = "ws-btn accent";
      btnObGen.textContent = "✨ Generate";
      const btnObClose = document.createElement("button");
      btnObClose.className = "ws-btn";
      btnObClose.textContent = "×";
      btnObClose.title = "Hide tip";
      onboardActs.append(btnObModel, btnObGen, btnObClose);
      onboardEl.append(onboardTxt, onboardActs);

      // --- PROGRESS BAR ---
      const progEl = document.createElement("div");
      progEl.className = "ws-progress";
      const progText = document.createElement("span");
      const progBarWrap = document.createElement("div");
      progBarWrap.className = "ws-prog-bar-wrap";
      const progBar = document.createElement("div");
      progBar.className = "ws-prog-bar";
      progBarWrap.append(progBar);
      const btnStopGen = document.createElement("button");
      btnStopGen.className = "ws-btn danger";
      btnStopGen.textContent = "⏹ Stop";
      progEl.append(progText, progBarWrap, btnStopGen);

      // --- SLEEK PER-SLOT MATERIAL & COLOR POPOVER TRIGGERS ---
      const styleBarEl = document.createElement("div");
      styleBarEl.className = "ws-style-bar";

      const matTrigger = document.createElement("button");
      matTrigger.type = "button";
      matTrigger.className = "ws-picker-trigger";

      const colTrigger = document.createElement("button");
      colTrigger.type = "button";
      colTrigger.className = "ws-picker-trigger";

      styleBarEl.append(matTrigger, colTrigger);

      const subcatsEl = document.createElement("div");
      subcatsEl.className = "ws-subcats";

      const searchInput = document.createElement("input");
      searchInput.className = "ws-input";
      searchInput.style.flex = "none";
      searchInput.placeholder = "🔍 Search outfits, fabrics, styles (denim, blazer, silk, boots...)";

      // --- SCROLLABLE CARD GRID / LIST ---
      const scrollEl = document.createElement("div");
      scrollEl.className = "ws-scroll";
      attachIsolatedWheel(scrollEl);

      // --- DISMISSIBLE FIT CHECK PANEL ---
      const insightsEl = document.createElement("div");
      insightsEl.className = "ws-insights";

      // --- SUMMARY + CONDITION + EXTRA ---
      const summaryEl = document.createElement("div");
      summaryEl.className = "ws-summary";
      const chipsEl = document.createElement("div");
      chipsEl.className = "ws-chips";

      const bottomRow = document.createElement("div");
      bottomRow.className = "ws-bottom-row";
      const condSelect = document.createElement("select");
      condSelect.className = "ws-select";
      condSelect.style.flex = "0 0 185px";
      for (const cp of CONDITION_PRESETS) {
        const o = document.createElement("option");
        o.value = cp.id;
        o.textContent = cp.label;
        condSelect.append(o);
      }
      condSelect.value = state.condition || "";
      condSelect.classList.toggle("styled-active", Boolean(state.condition));

      const extraInput = document.createElement("input");
      extraInput.className = "ws-input";
      extraInput.placeholder = "➕ Add custom detail...";
      extraInput.value = state.customExtra || "";
      bottomRow.append(condSelect, extraInput);
      summaryEl.append(chipsEl, bottomRow);

      const importInput = document.createElement("input");
      importInput.type = "file";
      importInput.accept = "application/json,.json";
      importInput.style.display = "none";

      const overlayHost = document.createElement("div");
      overlayHost.style.display = "contents";

      root.append(
        vtonWorkflowList,
        genderBar,
        topbar,
        settingsEl,
        tabsRow,
        onboardEl,
        progEl,
        styleBarEl,
        subcatsEl,
        searchInput,
        scrollEl,
        insightsEl,
        summaryEl,
        importInput,
        overlayHost
      );

      // --- OVERLAY / POPOVER ENGINE (IN-NODE, ESC-DISMISSIBLE, WHEEL-ISOLATED) ---
      function closeOverlay() {
        if (activeOverlayCleanup) {
          activeOverlayCleanup();
          activeOverlayCleanup = null;
        }
        overlayHost.innerHTML = "";
      }

      function openSheet({ title, subtitle = "", buildTools = null, buildBody, buildFooter = null }) {
        closeOverlay();
        const overlay = document.createElement("div");
        overlay.className = "ws-overlay";
        overlay.addEventListener("pointerdown", (e) => e.stopPropagation());
        overlay.addEventListener("wheel", (e) => {
          e.preventDefault();
          e.stopPropagation();
        }, { passive: false });
        overlay.onclick = (e) => {
          if (e.target === overlay) closeOverlay();
        };

        const sheet = document.createElement("div");
        sheet.className = "ws-sheet";

        const head = document.createElement("div");
        head.className = "ws-sheet-head";
        const titleWrap = document.createElement("div");
        titleWrap.className = "ws-sheet-title";
        const tSpan = document.createElement("span");
        tSpan.textContent = title;
        titleWrap.append(tSpan);
        if (subtitle) {
          const sub = document.createElement("span");
          sub.className = "ws-sheet-sub";
          sub.textContent = subtitle;
          titleWrap.append(sub);
        }
        const closeBtn = document.createElement("button");
        closeBtn.type = "button";
        closeBtn.className = "ws-btn";
        closeBtn.textContent = "×";
        closeBtn.title = "Close (Esc)";
        closeBtn.onclick = closeOverlay;
        head.append(titleWrap, closeBtn);
        sheet.append(head);

        if (buildTools) {
          const toolsEl = document.createElement("div");
          toolsEl.className = "ws-sheet-tools";
          buildTools(toolsEl, closeOverlay);
          sheet.append(toolsEl);
        }

        const body = document.createElement("div");
        body.className = "ws-sheet-body";
        attachIsolatedWheel(body);
        buildBody(body, closeOverlay);
        sheet.append(body);

        if (buildFooter) {
          const foot = document.createElement("div");
          foot.className = "ws-sheet-foot";
          buildFooter(foot, closeOverlay);
          sheet.append(foot);
        }

        overlay.append(sheet);
        overlayHost.append(overlay);

        const onKey = (ev) => {
          if (ev.key === "Escape") {
            ev.stopPropagation();
            closeOverlay();
          }
        };
        window.addEventListener("keydown", onKey, true);
        activeOverlayCleanup = () => window.removeEventListener("keydown", onKey, true);
      }

      // --- MATERIAL PHOTO SWATCH POPOVER ---
      function openMaterialPopover() {
        if (!STYLED_SLOTS.has(state.activeSlot)) return;
        const slot = state.activeSlot;
        const curMat = state.slotStyle[slot]?.material || "";
        const mats = getMaterialsList();
        let matQuery = "";
        let gridHost = null;

        const renderMatGrid = () => {
          if (!gridHost) return;
          gridHost.innerHTML = "";
          const q = matQuery.trim().toLowerCase();
          const filtered = q
            ? mats.filter((m) => m.label.toLowerCase().includes(q) || m.value.toLowerCase().includes(q))
            : mats;

          const grid = document.createElement("div");
          grid.className = "ws-mat-grid";

          if (!q) {
            const defCard = document.createElement("button");
            defCard.type = "button";
            defCard.className = "ws-mat-card default-tile" + (!curMat ? " selected" : "");
            defCard.innerHTML = `
              <div class="ws-card-thumb">
                <div class="ws-card-placeholder"><span style="font-size:20px;opacity:0.8">∅</span><span>Original Fabric</span></div>
                <span class="ws-card-check">✓</span>
              </div>
              <div class="ws-card-label">Default</div>
            `;
            defCard.onclick = () => {
              state.slotStyle[slot].material = "";
              syncPromptOutput(true);
              render();
              closeOverlay();
            };
            grid.append(defCard);
          }

          for (const m of filtered) {
            const isSel = curMat === m.value;
            const card = document.createElement("button");
            card.type = "button";
            card.className = "ws-mat-card" + (isSel ? " selected" : "");
            card.title = `${m.label}\n${m.value}`;

            const thumbWrap = document.createElement("div");
            thumbWrap.className = "ws-card-thumb";
            if (m.thumbUrl) {
              const img = document.createElement("img");
              img.src = m.thumbUrl;
              img.loading = "lazy";
              img.decoding = "async";
              img.alt = m.label;
              thumbWrap.append(img);
            } else {
              const ph = document.createElement("div");
              ph.className = "ws-card-placeholder";
              ph.innerHTML = `<span style="font-size:18px;opacity:0.7">🧵</span><span>No swatch</span>`;
              thumbWrap.append(ph);
            }

            const chk = document.createElement("span");
            chk.className = "ws-card-check";
            chk.textContent = "✓";
            thumbWrap.append(chk);

            const regen = document.createElement("span");
            regen.className = "ws-card-regen";
            regen.title = "Regenerate this fabric swatch preview";
            regen.textContent = "↻";
            regen.onclick = (ev) => {
              ev.stopPropagation();
              startThumbGeneration({ ids: [m.id], force: true });
              closeOverlay();
            };
            thumbWrap.append(regen);

            const lbl = document.createElement("div");
            lbl.className = "ws-card-label";
            lbl.textContent = m.label;

            card.append(thumbWrap, lbl);
            card.onclick = () => {
              state.slotStyle[slot].material = isSel ? "" : m.value;
              syncPromptOutput(true);
              render();
              closeOverlay();
            };
            grid.append(card);
          }

          if (!filtered.length) {
            gridHost.innerHTML = `<div class="ws-muted">No matching fabrics found.</div>`;
          } else {
            gridHost.append(grid);
          }
        };

        openSheet({
          title: "Fabric & Material",
          subtitle: SLOT_TITLES[slot] || slot,
          buildTools: (toolsEl, close) => {
            const inp = document.createElement("input");
            inp.className = "ws-input";
            inp.placeholder = "🔍 Filter fabrics (silk, denim, leather, velvet, wool...)";
            inp.addEventListener("input", () => {
              matQuery = inp.value;
              renderMatGrid();
            });
            const btnReset = document.createElement("button");
            btnReset.type = "button";
            btnReset.className = "ws-btn";
            btnReset.textContent = "Reset";
            btnReset.disabled = !curMat;
            btnReset.onclick = () => {
              state.slotStyle[slot].material = "";
              syncPromptOutput(true);
              render();
              close();
            };
            toolsEl.append(inp, btnReset);
            setTimeout(() => inp.focus(), 20);
          },
          buildBody: (body) => {
            gridHost = body;
            renderMatGrid();
          },
        });
      }

      // --- COLOR PALETTE POPOVER ---
      function openColorPopover() {
        if (!STYLED_SLOTS.has(state.activeSlot)) return;
        const slot = state.activeSlot;
        const curCol = state.slotStyle[slot]?.color || "";
        const cols = getColorsList();

        openSheet({
          title: "Color Override",
          subtitle: SLOT_TITLES[slot] || slot,
          buildTools: (toolsEl, close) => {
            const hint = document.createElement("span");
            hint.style.cssText = "font-size:11px;color:#8c96aa;flex:1;";
            hint.textContent = "Overrides conflicting base colors automatically for this slot.";
            const btnReset = document.createElement("button");
            btnReset.type = "button";
            btnReset.className = "ws-btn";
            btnReset.textContent = "Reset";
            btnReset.disabled = !curCol;
            btnReset.onclick = () => {
              state.slotStyle[slot].color = "";
              syncPromptOutput(true);
              render();
              close();
            };
            toolsEl.append(hint, btnReset);
          },
          buildBody: (body, close) => {
            const grid = document.createElement("div");
            grid.className = "ws-col-grid";

            const defCard = document.createElement("button");
            defCard.type = "button";
            defCard.className = "ws-col-card" + (!curCol ? " selected" : "");
            defCard.innerHTML = `
              <span class="ws-col-dot" style="background:conic-gradient(#ec4899,#f59e0b,#10b981,#3b82f6,#8b5cf6,#ec4899);opacity:0.8"></span>
              <span class="ws-col-name">Default</span>
            `;
            defCard.onclick = () => {
              state.slotStyle[slot].color = "";
              syncPromptOutput(true);
              render();
              close();
            };
            grid.append(defCard);

            for (const c of cols) {
              const isSel = curCol === c.value;
              const card = document.createElement("button");
              card.type = "button";
              card.className = "ws-col-card" + (isSel ? " selected" : "");
              card.title = `${c.label} (${c.value})`;
              const dot = document.createElement("span");
              dot.className = "ws-col-dot";
              dot.style.background = swatchCssForColor(c.value);
              const name = document.createElement("span");
              name.className = "ws-col-name";
              name.textContent = c.label;
              card.append(dot, name);
              card.onclick = () => {
                state.slotStyle[slot].color = isSel ? "" : c.value;
                syncPromptOutput(true);
                render();
                close();
              };
              grid.append(card);
            }
            body.append(grid);
          },
        });
      }

      // --- UNIFIED PRESETS & HISTORY STUDIO SHEET ---
      function summarizeState(st) {
        const sel = st?.selected || {};
        const names = [];
        if ((st?.mode || "full") === "full") {
          if (sel.outfit) names.push(findLabelByValue("outfit", sel.outfit));
        } else {
          if (sel.top) names.push(findLabelByValue("top", sel.top));
          if (sel.outerwear) names.push(findLabelByValue("outerwear", sel.outerwear));
          if (sel.bottom) names.push(findLabelByValue("bottom", sel.bottom));
        }
        if (sel.footwear) names.push(findLabelByValue("footwear", sel.footwear));
        if (Array.isArray(sel.accessories) && sel.accessories.length) {
          names.push(`+${sel.accessories.length} acc`);
        }
        return names.length ? names.join(" · ") : "Empty outfit";
      }

      async function refreshPresetBadge() {
        try {
          const resp = await api.fetchApi("/wardrobe_studio/presets", { cache: "no-store" });
          if (!resp.ok) return;
          const data = await resp.json();
          presetCount = Array.isArray(data.presets) ? data.presets.length : 0;
          updatePresetsBtn();
        } catch (_) {}
      }

      function updatePresetsBtn() {
        btnPresets.innerHTML = presetCount > 0
          ? `★ Presets <span class="ws-btn-badge">${presetCount}</span>`
          : `★ Presets`;
      }

      async function openPresetsSheet(initialTab = "presets") {
        let activeTab = initialTab;
        let presets = [];
        let history = [];
        let bodyEl = null;
        let tabPresetsBtn = null;
        let tabHistBtn = null;

        const fetchData = async () => {
          const [pResp, hResp] = await Promise.all([
            api.fetchApi("/wardrobe_studio/presets", { cache: "no-store" }),
            api.fetchApi("/wardrobe_studio/history", { cache: "no-store" }),
          ]);
          presets = pResp.ok ? (await pResp.json()).presets || [] : [];
          history = hResp.ok ? (await hResp.json()).history || [] : [];
          presetCount = presets.length;
          updatePresetsBtn();
        };

        try {
          await fetchData();
        } catch (err) {
          showUiError("Could not load studio presets.");
          return;
        }

        const renderSheetBody = () => {
          if (!bodyEl) return;
          tabPresetsBtn?.classList.toggle("active", activeTab === "presets");
          tabHistBtn?.classList.toggle("active", activeTab === "history");
          bodyEl.innerHTML = "";

          if (activeTab === "presets") {
            const saveBar = document.createElement("div");
            saveBar.style.cssText = "display:flex;gap:6px;margin-bottom:10px;";
            const nameInp = document.createElement("input");
            nameInp.className = "ws-input";
            nameInp.placeholder = "Save current look as preset (e.g., Tokyo Streetwear)...";
            const saveBtn = document.createElement("button");
            saveBtn.type = "button";
            saveBtn.className = "ws-btn accent";
            saveBtn.textContent = "Save Preset";
            const doSave = async () => {
              const nm = nameInp.value.trim();
              if (!nm) return;
              saveBtn.disabled = true;
              const resp = await api.fetchApi("/wardrobe_studio/presets", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ name: nm, state, summary: summarizeState(state) }),
              });
              saveBtn.disabled = false;
              if (resp.ok) {
                nameInp.value = "";
                await fetchData();
                renderSheetBody();
              }
            };
            saveBtn.onclick = doSave;
            nameInp.addEventListener("keydown", (e) => {
              if (e.key === "Enter") doSave();
            });
            saveBar.append(nameInp, saveBtn);
            bodyEl.append(saveBar);

            if (!presets.length) {
              bodyEl.insertAdjacentHTML("beforeend", `<div class="ws-muted">No saved presets yet. Enter a name above to bookmark your current outfit.</div>`);
              return;
            }

            const list = document.createElement("div");
            list.className = "ws-preset-list";
            for (const preset of presets) {
              const pst = preset.state || {};
              const g = pst.gender === "men" ? "men" : "women";
              const row = document.createElement("div");
              row.className = "ws-preset-row";

              const info = document.createElement("div");
              info.className = "ws-preset-info";
              const top = document.createElement("div");
              top.className = "ws-preset-top";
              const nm = document.createElement("span");
              nm.className = "ws-preset-name";
              nm.textContent = preset.name;
              const gTag = document.createElement("span");
              gTag.className = `ws-mini-tag ${g}`;
              gTag.textContent = g;
              const mTag = document.createElement("span");
              mTag.className = "ws-mini-tag";
              mTag.textContent = pst.mode === "split" ? "Mix & Match" : "Full";
              top.append(nm, gTag, mTag);

              const sum = document.createElement("div");
              sum.className = "ws-preset-summary";
              sum.textContent = preset.summary || summarizeState(pst);
              info.append(top, sum);

              const acts = document.createElement("div");
              acts.className = "ws-preset-acts";
              const btnLoad = document.createElement("button");
              btnLoad.type = "button";
              btnLoad.className = "ws-btn accent";
              btnLoad.textContent = "Load";
              btnLoad.onclick = () => {
                applyStudioState(pst, false);
                closeOverlay();
              };
              const btnDel = document.createElement("button");
              btnDel.type = "button";
              btnDel.className = "ws-btn danger";
              btnDel.textContent = "🗑";
              btnDel.title = "Delete preset";
              btnDel.onclick = async () => {
                await api.fetchApi(`/wardrobe_studio/presets/${encodeURIComponent(preset.name)}`, { method: "DELETE" });
                await fetchData();
                renderSheetBody();
              };
              acts.append(btnLoad, btnDel);
              row.append(info, acts);
              list.append(row);
            }
            bodyEl.append(list);
          } else {
            if (!history.length) {
              bodyEl.innerHTML = `<div class="ws-muted">No recent outfit history yet. Pick cards to build looks automatically tracked here.</div>`;
              return;
            }
            const topBar = document.createElement("div");
            topBar.style.cssText = "display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;";
            const cnt = document.createElement("span");
            cnt.style.cssText = "font-size:11px;color:#8c96aa;";
            cnt.textContent = `Last ${history.length} unique outfit states`;
            const btnClrH = document.createElement("button");
            btnClrH.type = "button";
            btnClrH.className = "ws-btn";
            btnClrH.textContent = "Clear History";
            btnClrH.onclick = async () => {
              await api.fetchApi("/wardrobe_studio/history", { method: "DELETE" });
              await fetchData();
              renderSheetBody();
            };
            topBar.append(cnt, btnClrH);
            bodyEl.append(topBar);

            const list = document.createElement("div");
            list.className = "ws-preset-list";
            for (const entry of history) {
              const hst = entry.state || {};
              const g = hst.gender === "men" ? "men" : "women";
              const row = document.createElement("div");
              row.className = "ws-preset-row";

              const info = document.createElement("div");
              info.className = "ws-preset-info";
              const top = document.createElement("div");
              top.className = "ws-preset-top";
              const gTag = document.createElement("span");
              gTag.className = `ws-mini-tag ${g}`;
              gTag.textContent = g;
              const mTag = document.createElement("span");
              mTag.className = "ws-mini-tag";
              mTag.textContent = hst.mode === "split" ? "Mix & Match" : "Full";
              const ts = document.createElement("span");
              ts.style.cssText = "font-size:10px;color:#78849b;";
              ts.textContent = formatRelativeTime(entry.timestamp);
              top.append(gTag, mTag, ts);

              const sum = document.createElement("div");
              sum.className = "ws-preset-summary";
              sum.textContent = entry.summary || summarizeState(hst);
              info.append(top, sum);

              const btnRes = document.createElement("button");
              btnRes.type = "button";
              btnRes.className = "ws-btn";
              btnRes.textContent = "Restore";
              btnRes.onclick = () => {
                applyStudioState(hst, false);
                closeOverlay();
              };
              row.append(info, btnRes);
              list.append(row);
            }
            bodyEl.append(list);
          }
        };

        openSheet({
          title: "Studio Presets & History",
          buildTools: (toolsEl) => {
            const sw = document.createElement("div");
            sw.className = "ws-mode-switch";
            tabPresetsBtn = document.createElement("button");
            tabPresetsBtn.type = "button";
            tabPresetsBtn.className = "ws-mode-btn";
            tabPresetsBtn.textContent = `Saved Presets (${presets.length})`;
            tabPresetsBtn.onclick = () => {
              activeTab = "presets";
              renderSheetBody();
            };
            tabHistBtn = document.createElement("button");
            tabHistBtn.type = "button";
            tabHistBtn.className = "ws-mode-btn";
            tabHistBtn.textContent = `Recent History (${history.length})`;
            tabHistBtn.onclick = () => {
              activeTab = "history";
              renderSheetBody();
            };
            sw.append(tabPresetsBtn, tabHistBtn);
            toolsEl.append(sw);
          },
          buildBody: (body) => {
            bodyEl = body;
            renderSheetBody();
          },
          buildFooter: (foot, close) => {
            const left = document.createElement("div");
            left.style.cssText = "display:flex;gap:5px;";
            const bExp = document.createElement("button");
            bExp.type = "button";
            bExp.className = "ws-btn";
            bExp.textContent = "↓ Export JSON";
            bExp.onclick = () => exportState();
            const bImp = document.createElement("button");
            bImp.type = "button";
            bImp.className = "ws-btn";
            bImp.textContent = "↑ Import JSON";
            bImp.onclick = () => {
              close();
              importInput.click();
            };
            left.append(bExp, bImp);
            const bClose = document.createElement("button");
            bClose.type = "button";
            bClose.className = "ws-btn";
            bClose.textContent = "Close";
            bClose.onclick = close;
            foot.append(left, bClose);
          },
        });
      }

      // --- HELPERS ---
      function fillSelect(sel, options, currentVal) {
        sel.innerHTML = "";
        const empty = document.createElement("option");
        empty.value = "";
        empty.textContent = options.length ? "— Select —" : "(none installed)";
        sel.append(empty);
        for (const v of options) {
          const o = document.createElement("option");
          o.value = v;
          o.textContent = v;
          sel.append(o);
        }
        if (currentVal && !options.includes(currentVal)) {
          const o = document.createElement("option");
          o.value = currentVal;
          o.textContent = currentVal;
          sel.append(o);
        }
        sel.value = currentVal || "";
      }

      function updateSettingsVisibility() {
        const p = selPreset.value || "sdxl_turbo";
        const presetMeta = modelInfo?.presets?.[p];
        const fields = new Set(presetMeta?.fields || ["checkpoint"]);
        fCkpt.style.display = fields.has("checkpoint") ? "flex" : "none";
        fUnet.style.display = fields.has("unet") ? "flex" : "none";
        fClip.style.display = fields.has("clip") ? "flex" : "none";
        fVae.style.display = fields.has("vae") ? "flex" : "none";
        fLora.style.display = fields.has("lora") ? "flex" : "none";
        fCustomJson.style.display = fields.has("custom_workflow_path") ? "flex" : "none";
        fPersonImage.style.display = fields.has("person_image") ? "flex" : "none";
        fGarmentImage.style.display = fields.has("garment_image") ? "flex" : "none";
        fMaskImage.style.display = fields.has("mask_image") ? "flex" : "none";
      }

      function collectSettingsFromUI() {
        const p = selPreset.value || "sdxl_turbo";
        const defs = modelInfo?.presets?.[p]?.defaults || {};
        const sz = Math.max(256, parseInt(inpWidth.value || defs.width || 768, 10));
        return {
          preset: p,
          checkpoint: selCkpt.value,
          unet: selUnet.value,
          clip: selClip.value,
          vae: selVae.value,
          lora: selLora.value,
          custom_workflow_path: inpCustomJson.value.trim(),
          person_image: inpPersonImage.value.trim(),
          garment_image: inpGarmentImage.value.trim(),
          mask_image: inpMaskImage.value.trim(),
          width: sz,
          height: sz,
          steps: Math.max(1, parseInt(inpSteps.value || defs.steps || 8, 10)),
          cfg: parseFloat(inpCfg.value || defs.cfg || 1.0),
          sampler_name: selSampler.value || defs.sampler_name || "euler",
          scheduler: selScheduler.value || defs.scheduler || "simple",
        };
      }

      async function loadModelsAndSettings() {
        try {
          const resp = await api.fetchApi("/wardrobe_studio/models", { cache: "no-store" });
          modelInfo = await resp.json();
          const s = modelInfo.settings || {};
          const m = modelInfo.models || {};
          vtonWorkflowList.innerHTML = "";
          for (const path of m.vton_workflows || []) {
            const option = document.createElement("option");
            option.value = path;
            vtonWorkflowList.append(option);
          }

          selPreset.innerHTML = "";
          for (const [pid, meta] of Object.entries(modelInfo.presets || {})) {
            const o = document.createElement("option");
            o.value = pid;
            o.textContent = meta.name;
            selPreset.append(o);
          }
          selPreset.value = s.preset || "sdxl_turbo";

          fillSelect(selCkpt, m.checkpoints || [], s.checkpoint);
          fillSelect(selUnet, m.unets || [], s.unet);
          fillSelect(selClip, m.clips || [], s.clip);
          fillSelect(selVae, m.vaes || [], s.vae);
          fillSelect(selLora, m.loras || [], s.lora);
          inpCustomJson.value = s.custom_workflow_path || "";
          inpPersonImage.value = s.person_image || "";
          inpGarmentImage.value = s.garment_image || "";
          inpMaskImage.value = s.mask_image || "";
          inpWidth.value = String(s.width || 768);
          inpSteps.value = String(s.steps || 6);
          inpCfg.value = String(s.cfg ?? 1.8);
          selSampler.value = s.sampler_name || "euler";
          selScheduler.value = s.scheduler || "simple";
          updateSettingsVisibility();
        } catch (err) {
          console.warn("[WardrobeStudio] Failed to load models:", err);
        }
      }

      selPreset.addEventListener("change", () => {
        const defs = modelInfo?.presets?.[selPreset.value]?.defaults;
        if (defs) {
          inpWidth.value = String(defs.width || 768);
          inpSteps.value = String(defs.steps || 20);
          inpCfg.value = String(defs.cfg ?? 6.5);
          selSampler.value = defs.sampler_name || "euler";
          selScheduler.value = defs.scheduler || "simple";
        }
        updateSettingsVisibility();
      });

      btnSettings.onclick = () => {
        settingsOpen = !settingsOpen;
        settingsEl.classList.toggle("open", settingsOpen);
        btnSettings.classList.toggle("active-toggle", settingsOpen);
        if (settingsOpen && !modelInfo) loadModelsAndSettings();
      };

      btnSaveSet.onclick = async () => {
        const payload = collectSettingsFromUI();
        await api.fetchApi("/wardrobe_studio/settings", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        btnSaveSet.textContent = "Saved ✓";
        setTimeout(() => (btnSaveSet.textContent = "Save"), 1400);
      };
      btnSetGenMissing.onclick = () => startThumbGeneration("__all__");
      btnSetRegenTab.onclick = () => {
        const fobj = getCurrentFileObj();
        if (fobj) startThumbGeneration({ file: fobj.file, force: true });
      };

      function getVisibleTabs() {
        const base =
          state.mode === "full"
            ? [{ id: "outfit", label: "Outfit" }]
            : [
                { id: "top", label: "Top" },
                { id: "outerwear", label: "Outerwear" },
                { id: "bottom", label: "Bottom" },
              ];
        const tail = [];
        if (state.gender !== "men") tail.push({ id: "hosiery", label: "Hosiery" });
        tail.push({ id: "footwear", label: "Footwear" }, { id: "accessories", label: "Accessories" });
        return [...base, ...tail];
      }

      function slotSelectionCount(slotId) {
        if (slotId === "accessories") return state.selected.accessories.length;
        return state.selected[slotId] ? 1 : 0;
      }

      function getMaterialsList() {
        return catalog?.groups?.material?.[0]?.items || [];
      }
      function getColorsList() {
        return catalog?.groups?.color?.[0]?.items || [];
      }
      function findItemInList(list, val) {
        return list.find((x) => x.value === val) || null;
      }
      function labelInList(list, val) {
        const found = findItemInList(list, val);
        return found ? found.label : val;
      }
      function findLabelByValue(slotId, val) {
        for (const f of catalog?.groups?.[slotId] || []) {
          const hit = f.items.find((x) => x.value === val);
          if (hit) return hit.label;
        }
        return val.length > 36 ? val.slice(0, 36) + "…" : val;
      }

      function buildWearingString() {
        const pieces = [];
        const addStyled = (slotId, prefix = "") => {
          const raw = state.selected[slotId];
          if (!raw) return;
          const st = state.slotStyle[slotId] || { material: "", color: "" };
          const styled = composeStyledPiece(raw, st.color, st.material);
          pieces.push(prefix ? `${prefix} ${styled}` : styled);
        };

        if (state.mode === "full") {
          addStyled("outfit");
        } else {
          addStyled("top");
          addStyled("outerwear", "layered with");
          addStyled("bottom");
        }
        if (state.gender !== "men") addStyled("hosiery");
        addStyled("footwear");
        for (const acc of state.selected.accessories) {
          if (acc) pieces.push(acc);
        }
        const condObj = CONDITION_PRESETS.find((c) => c.id === state.condition);
        if (condObj?.prompt) pieces.push(condObj.prompt);
        if (state.customExtra?.trim()) pieces.push(state.customExtra.trim());
        return pieces.map((p) => p.replace(/^[\s,.]+|[\s,.]+$/g, "")).filter(Boolean).join(", ");
      }

      function syncPromptOutput(recordHistory = false) {
        const out = buildWearingString();
        if (textWidget) {
          textWidget.value = out;
          if (textWidget.inputEl) textWidget.inputEl.value = out;
        }
        node.properties._ws_state = state;
        if (recordHistory) {
          clearTimeout(historyTimer);
          historyTimer = setTimeout(() => {
            api.fetchApi("/wardrobe_studio/history", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ state, summary: summarizeState(state) }),
            }).catch(() => {});
          }, 1000);
        }
      }

      function applyStudioState(next, recordHistory = false) {
        if (!next || typeof next !== "object") throw new Error("Invalid studio state");
        Object.assign(state, structuredClone(defaultState), next);
        state.gender = state.gender === "men" ? "men" : "women";
        state.mode = state.mode === "split" ? "split" : "full";
        state.selected = Object.assign(structuredClone(defaultState.selected), next.selected || {});
        state.slotStyle = Object.assign(structuredClone(defaultState.slotStyle), next.slotStyle || {});
        for (const s of STYLED_SLOTS) {
          state.slotStyle[s] = Object.assign({ material: "", color: "" }, state.slotStyle[s] || {});
        }
        if (!Array.isArray(state.selected.accessories)) state.selected.accessories = [];
        condSelect.value = state.condition || "";
        condSelect.classList.toggle("styled-active", Boolean(state.condition));
        extraInput.value = state.customExtra || "";
        syncPromptOutput(recordHistory);
        render();
      }

      function showUiError(message) {
        insightsEl.innerHTML = `
          <div class="ws-insight-head">
            <span style="color:#fecaca">Notice</span>
            <button type="button" class="ws-btn" style="padding:1px 6px">×</button>
          </div>
          <div class="ws-insight-item" style="color:#fecaca">${message}</div>
        `;
        insightsEl.querySelector("button").onclick = () => {
          insightsEl.classList.remove("visible");
          btnInsights.classList.remove("active-toggle");
        };
        insightsEl.classList.add("visible");
      }

      async function toggleInsights() {
        if (insightsEl.classList.contains("visible")) {
          insightsEl.classList.remove("visible");
          btnInsights.classList.remove("active-toggle");
          return;
        }
        btnInsights.classList.add("active-toggle");
        try {
          const resp = await api.fetchApi("/wardrobe_studio/analyze", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(state),
          });
          const data = await resp.json();
          const sc = Number(data.score ?? 0);
          const tier = sc >= 85 ? "good" : sc >= 60 ? "mid" : "low";

          insightsEl.innerHTML = "";
          const head = document.createElement("div");
          head.className = "ws-insight-head";
          const left = document.createElement("span");
          left.textContent = "Outfit Fit Check";
          const right = document.createElement("div");
          right.style.cssText = "display:flex;align-items:center;gap:6px;";
          const pill = document.createElement("span");
          pill.className = `ws-score-pill ${tier}`;
          pill.textContent = `${sc}/100`;
          const xBtn = document.createElement("button");
          xBtn.type = "button";
          xBtn.className = "ws-btn";
          xBtn.style.padding = "1px 6px";
          xBtn.textContent = "×";
          xBtn.onclick = () => {
            insightsEl.classList.remove("visible");
            btnInsights.classList.remove("active-toggle");
          };
          right.append(pill, xBtn);
          head.append(left, right);
          insightsEl.append(head);

          for (const w of data.warnings || []) {
            const row = document.createElement("div");
            row.className = `ws-insight-item ${w.level === "warning" ? "warning" : ""}`;
            row.textContent = `${w.level === "warning" ? "⚠" : "•"} ${w.message}`;
            insightsEl.append(row);
          }
          for (const s of data.suggestions || []) {
            const row = document.createElement("div");
            row.className = "ws-insight-item tip";
            row.textContent = `✓ ${s}`;
            insightsEl.append(row);
          }
          insightsEl.classList.add("visible");
        } catch (err) {
          showUiError("Could not run Fit Check right now.");
        }
      }

      function exportState() {
        const blob = new Blob(
          [JSON.stringify({ schema: "wardrobe-studio-state", version: 2, exportedAt: new Date().toISOString(), state }, null, 2)],
          { type: "application/json" }
        );
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "wardrobe-studio-outfit.json";
        a.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      }

      function renderStyleTriggers() {
        const isStyled = STYLED_SLOTS.has(state.activeSlot);
        styleBarEl.style.display = isStyled ? "grid" : "none";
        if (!isStyled) return;
        const cur = state.slotStyle[state.activeSlot] || { material: "", color: "" };
        const mats = getMaterialsList();
        const cols = getColorsList();

        // Material Trigger Pill (with REAL WebP macro swatch!)
        const matItem = cur.material ? findItemInList(mats, cur.material) : null;
        matTrigger.classList.toggle("has-value", Boolean(cur.material));
        matTrigger.innerHTML = "";
        const mThumb = document.createElement("span");
        mThumb.className = "ws-trigger-thumb";
        if (matItem?.thumbUrl) {
          const img = document.createElement("img");
          img.src = matItem.thumbUrl;
          img.alt = matItem.label;
          mThumb.append(img);
        } else {
          mThumb.textContent = "🧵";
        }
        const mMeta = document.createElement("span");
        mMeta.className = "ws-trigger-meta";
        mMeta.innerHTML = `<span class="ws-trigger-kicker">Material</span><span class="ws-trigger-val">${matItem ? matItem.label : "Default"}</span>`;
        matTrigger.append(mThumb, mMeta);
        if (cur.material) {
          const x = document.createElement("span");
          x.className = "ws-trigger-clear";
          x.title = "Reset material";
          x.textContent = "×";
          x.onclick = (ev) => {
            ev.stopPropagation();
            state.slotStyle[state.activeSlot].material = "";
            syncPromptOutput(true);
            render();
          };
          matTrigger.append(x);
        }
        const mCaret = document.createElement("span");
        mCaret.className = "ws-trigger-caret";
        mCaret.textContent = "▾";
        matTrigger.append(mCaret);

        // Color Trigger Pill (with exact true color tile!)
        const colItem = cur.color ? findItemInList(cols, cur.color) : null;
        colTrigger.classList.toggle("has-value", Boolean(cur.color));
        colTrigger.innerHTML = "";
        const cThumb = document.createElement("span");
        cThumb.className = "ws-trigger-thumb";
        if (cur.color) {
          cThumb.style.background = swatchCssForColor(cur.color);
          cThumb.style.borderColor = "rgba(255,255,255,0.28)";
        } else {
          cThumb.style.background = "conic-gradient(#ec4899,#f59e0b,#10b981,#3b82f6,#8b5cf6,#ec4899)";
          cThumb.style.opacity = "0.65";
        }
        const cMeta = document.createElement("span");
        cMeta.className = "ws-trigger-meta";
        cMeta.innerHTML = `<span class="ws-trigger-kicker">Color</span><span class="ws-trigger-val">${colItem ? colItem.label : "Default"}</span>`;
        colTrigger.append(cThumb, cMeta);
        if (cur.color) {
          const x = document.createElement("span");
          x.className = "ws-trigger-clear";
          x.title = "Reset color";
          x.textContent = "×";
          x.onclick = (ev) => {
            ev.stopPropagation();
            state.slotStyle[state.activeSlot].color = "";
            syncPromptOutput(true);
            render();
          };
          colTrigger.append(x);
        }
        const cCaret = document.createElement("span");
        cCaret.className = "ws-trigger-caret";
        cCaret.textContent = "▾";
        colTrigger.append(cCaret);
      }

      matTrigger.onclick = () => openMaterialPopover();
      colTrigger.onclick = () => openColorPopover();

      function getSlotFiles(slotId) {
        const all = catalog?.groups?.[slotId] || [];
        return all.filter((f) => f.gender === state.gender || f.gender === "unisex");
      }

      function getCurrentFileObj() {
        const files = getSlotFiles(state.activeSlot);
        if (!files.length) return null;
        let af = state.activeFileBySlot[state.activeSlot];
        if (!files.some((f) => f.file === af)) {
          af = files[0].file;
          state.activeFileBySlot[state.activeSlot] = af;
        }
        return files.find((f) => f.file === af) || files[0];
      }

      function render() {
        syncRootHeight();
        btnWomen.classList.toggle("active", state.gender === "women");
        btnMen.classList.toggle("active", false);
        btnMen.classList.toggle("men-active", state.gender === "men");
        btnFull.classList.toggle("active", state.mode === "full");
        btnSplit.classList.toggle("active", state.mode === "split");
        btnView.textContent = state.viewMode === "grid" ? "⊞ Cards" : "☰ List";
        updatePresetsBtn();

        const visibleTabs = getVisibleTabs();
        if (!visibleTabs.some((t) => t.id === state.activeSlot)) {
          state.activeSlot = visibleTabs[0].id;
        }

        tabsEl.innerHTML = "";
        for (const tab of visibleTabs) {
          const b = document.createElement("button");
          b.className = "ws-tab" + (state.activeSlot === tab.id ? " active" : "");
          b.textContent = tab.label;
          const cnt = slotSelectionCount(tab.id);
          if (cnt > 0) {
            const dot = document.createElement("span");
            dot.className = "ws-dot";
            dot.textContent = String(cnt);
            b.append(dot);
          }
          b.onclick = () => {
            state.activeSlot = tab.id;
            searchQuery = "";
            searchInput.value = "";
            scrollEl.scrollTop = 0;
            render();
          };
          tabsEl.append(b);
        }

        renderStyleTriggers();

        subcatsEl.innerHTML = "";
        scrollEl.innerHTML = "";
        const files = getSlotFiles(state.activeSlot);
        const curFileObj = getCurrentFileObj();

        const missInFile = curFileObj?.missing || 0;
        const missAll = catalog?.missing_total || 0;
        btnGenTab.style.display = missInFile > 0 ? "inline-flex" : "none";
        btnGenTab.textContent = `✨ Previews (${missInFile})`;
        btnGenAll.style.display = missAll > 0 && missAll !== missInFile ? "inline-flex" : "none";
        btnGenAll.textContent = `All (${missAll})`;
        btnSetGenMissing.textContent = missAll > 0 ? `✨ Generate Missing (${missAll})` : "✓ All Previews Ready";
        btnSetGenMissing.disabled = missAll === 0;

        const showOnboard = !onboardDismissed && state.viewMode === "grid" && missInFile > 0 && !progEl.classList.contains("visible");
        onboardEl.classList.toggle("visible", showOnboard);
        btnObGen.textContent = `✨ Generate (${missInFile})`;

        if (catalogError) {
          scrollEl.innerHTML = `<div class="ws-error">${catalogError}<br><button class="ws-btn" style="margin-top:6px">Retry</button></div>`;
          scrollEl.querySelector("button")?.addEventListener("click", () => loadCatalog(true));
        } else if (!catalog) {
          scrollEl.innerHTML = `<div class="ws-muted">Loading wardrobe catalog...</div>`;
        } else if (!curFileObj) {
          scrollEl.innerHTML = `<div class="ws-muted">No .txt files found for this slot.</div>`;
        } else {
          if (files.length > 1) {
            for (const f of files) {
              const sb = document.createElement("button");
              sb.className = "ws-subcat" + (f.file === curFileObj.file ? " active" : "");
              sb.textContent = `${f.label} (${f.items.length})`;
              sb.onclick = () => {
                state.activeFileBySlot[state.activeSlot] = f.file;
                scrollEl.scrollTop = 0;
                render();
              };
              subcatsEl.append(sb);
            }
          }

          const q = searchQuery.trim().toLowerCase();
          const items = q
            ? curFileObj.items.filter(
                (x) =>
                  x.label.toLowerCase().includes(q) ||
                  x.value.toLowerCase().includes(q) ||
                  (Array.isArray(x.tags) && x.tags.some((t) => t.includes(q)))
              )
            : curFileObj.items;

          if (!items.length) {
            scrollEl.innerHTML = `<div class="ws-muted">No matching items found.</div>`;
          } else if (state.viewMode === "grid") {
            const grid = document.createElement("div");
            grid.className = "ws-grid";
            for (const item of items) {
              const isSel =
                state.activeSlot === "accessories"
                  ? state.selected.accessories.includes(item.value)
                  : state.selected[state.activeSlot] === item.value;

              const card = document.createElement("button");
              card.className = "ws-card" + (isSel ? " selected" : "");
              card.title = `${item.label}\n\n${item.value}`;

              const thumbWrap = document.createElement("div");
              thumbWrap.className = "ws-card-thumb";
              if (item.thumbUrl) {
                const img = document.createElement("img");
                img.src = item.thumbUrl;
                img.loading = "lazy";
                img.decoding = "async";
                img.alt = item.label;
                thumbWrap.append(img);
              } else {
                const ph = document.createElement("div");
                ph.className = "ws-card-placeholder";
                ph.innerHTML = `<span style="font-size:18px;opacity:0.7">✨</span><span>No preview</span>`;
                thumbWrap.append(ph);
              }

              const chk = document.createElement("span");
              chk.className = "ws-card-check";
              chk.textContent = "✓";
              thumbWrap.append(chk);

              const regen = document.createElement("span");
              regen.className = "ws-card-regen";
              regen.title = "Regenerate this preview card";
              regen.textContent = "↻";
              regen.onclick = (ev) => {
                ev.stopPropagation();
                startThumbGeneration({ ids: [item.id], force: true });
              };
              thumbWrap.append(regen);

              const lbl = document.createElement("div");
              lbl.className = "ws-card-label";
              lbl.textContent = item.label;

              card.append(thumbWrap, lbl);
              card.onclick = () => {
                if (state.activeSlot === "accessories") {
                  const idx = state.selected.accessories.indexOf(item.value);
                  if (idx >= 0) state.selected.accessories.splice(idx, 1);
                  else state.selected.accessories.push(item.value);
                } else {
                  state.selected[state.activeSlot] = isSel ? "" : item.value;
                }
                syncPromptOutput(true);
                render();
              };
              grid.append(card);
            }
            scrollEl.append(grid);
          } else {
            const list = document.createElement("div");
            list.className = "ws-list";
            for (const item of items) {
              const isSel =
                state.activeSlot === "accessories"
                  ? state.selected.accessories.includes(item.value)
                  : state.selected[state.activeSlot] === item.value;
              const row = document.createElement("button");
              row.className = "ws-row-item" + (isSel ? " selected" : "");
              row.title = item.value;
              row.textContent = item.label;
              row.onclick = () => {
                if (state.activeSlot === "accessories") {
                  const idx = state.selected.accessories.indexOf(item.value);
                  if (idx >= 0) state.selected.accessories.splice(idx, 1);
                  else state.selected.accessories.push(item.value);
                } else {
                  state.selected[state.activeSlot] = isSel ? "" : item.value;
                }
                syncPromptOutput(true);
                render();
              };
              list.append(row);
            }
            scrollEl.append(list);
          }
        }

        // Chips
        chipsEl.innerHTML = "";
        const mats = getMaterialsList();
        const cols = getColorsList();
        const chipList = [];

        const pushSlotChip = (slotId, tag) => {
          const val = state.selected[slotId];
          if (!val) return;
          const st = state.slotStyle[slotId] || { material: "", color: "" };
          const mods = [];
          if (st.material) mods.push(labelInList(mats, st.material));
          if (st.color) mods.push(labelInList(cols, st.color));
          const niceName = findLabelByValue(slotId, val);
          const prefix = mods.length ? `${tag} [${mods.join(" · ")}]` : tag;
          chipList.push({
            slot: slotId,
            display: `${prefix}: ${niceName}`,
            full: composeStyledPiece(val, st.color, st.material),
            val,
          });
        };

        if (state.mode === "full") pushSlotChip("outfit", "Outfit");
        else {
          pushSlotChip("top", "Top");
          pushSlotChip("outerwear", "Outer");
          pushSlotChip("bottom", "Bottom");
        }
        if (state.gender !== "men") pushSlotChip("hosiery", "Hosiery");
        pushSlotChip("footwear", "Shoes");
        for (const a of state.selected.accessories) {
          chipList.push({
            slot: "accessories",
            display: `Acc: ${findLabelByValue("accessories", a)}`,
            full: a,
            val: a,
          });
        }

        if (!chipList.length) {
          chipsEl.innerHTML = `<span class="ws-muted" style="padding:2px">Click any card above to build your outfit.</span>`;
        } else {
          for (const ch of chipList) {
            const c = document.createElement("span");
            c.className = "ws-chip";
            c.title = ch.full;
            const txt = document.createElement("span");
            txt.className = "ws-chip-txt";
            txt.textContent = ch.display;
            const x = document.createElement("button");
            x.className = "ws-chip-x";
            x.textContent = "×";
            x.onclick = () => {
              if (ch.slot === "accessories") {
                state.selected.accessories = state.selected.accessories.filter((v) => v !== ch.val);
              } else {
                state.selected[ch.slot] = "";
              }
              syncPromptOutput(true);
              render();
            };
            c.append(txt, x);
            chipsEl.append(c);
          }
        }
      }

      async function loadCatalog(preserveScroll = false) {
        const prevTop = scrollEl.scrollTop;
        try {
          const resp = await api.fetchApi("/wardrobe_studio/catalog", { cache: "no-store" });
          if (!resp.ok) throw new Error(`Catalog request failed (${resp.status})`);
          catalog = await resp.json();
          catalogError = "";
        } catch (err) {
          catalogError = "Wardrobe catalog could not be loaded.";
          console.error("[WardrobeStudio] Catalog fetch error:", err);
        }
        render();
        if (preserveScroll) scrollEl.scrollTop = prevTop;
      }

      async function pollThumbStatus() {
        try {
          const resp = await api.fetchApi("/wardrobe_studio/thumb_status", { cache: "no-store" });
          const st = await resp.json();
          if (st.running) {
            progEl.classList.add("visible");
            const pct = st.total ? Math.round((st.done / st.total) * 100) : 0;
            progBar.style.width = `${pct}%`;
            progText.textContent = `Generating: ${st.done}/${st.total} (${st.current_label || "..."})`;
            const curSeq = Number(st.seq || 0);
            if (curSeq > 0 && curSeq !== lastSeenSeq) {
              lastSeenSeq = curSeq;
              await loadCatalog(true);
            }
          } else {
            if (progEl.classList.contains("visible")) {
              progEl.classList.remove("visible");
              await loadCatalog(true);
            }
            if (pollTimer) {
              clearInterval(pollTimer);
              pollTimer = null;
            }
          }
        } catch (e) {
          console.warn("[WardrobeStudio] thumb_status error:", e);
        }
      }

      async function startThumbGeneration(payload) {
        try {
          const bodyObj = typeof payload === "string" ? { file: payload } : { ...payload };
          if (modelInfo) bodyObj.settings = collectSettingsFromUI();
          const resp = await api.fetchApi("/wardrobe_studio/generate_thumbs", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(bodyObj),
          });
          const res = await resp.json();
          if (res.started || res.reason === "already_running") {
            progEl.classList.add("visible");
            if (!pollTimer) pollTimer = setInterval(pollThumbStatus, 1800);
            pollThumbStatus();
          }
        } catch (err) {
          console.error("[WardrobeStudio] generate_thumbs error:", err);
        }
      }

      btnGenTab.onclick = () => {
        const fobj = getCurrentFileObj();
        if (fobj) startThumbGeneration(fobj.file);
      };
      btnObModel.onclick = () => {
        if (!settingsOpen) btnSettings.onclick();
      };
      btnObGen.onclick = () => {
        const fobj = getCurrentFileObj();
        if (fobj) startThumbGeneration(fobj.file);
      };
      btnObClose.onclick = () => {
        onboardDismissed = true;
        onboardEl.classList.remove("visible");
      };
      btnGenAll.onclick = () => startThumbGeneration("__all__");
      btnStopGen.onclick = async () => {
        await api.fetchApi("/wardrobe_studio/stop_thumbs", { method: "POST" });
        progText.textContent = "Stopping after current image...";
      };

      condSelect.addEventListener("change", () => {
        state.condition = condSelect.value;
        condSelect.classList.toggle("styled-active", Boolean(state.condition));
        syncPromptOutput(true);
      });

      btnWomen.onclick = () => {
        if (state.gender !== "women") {
          state.gender = "women";
          scrollEl.scrollTop = 0;
          syncPromptOutput(false);
          render();
        }
      };
      btnMen.onclick = () => {
        if (state.gender !== "men") {
          state.gender = "men";
          scrollEl.scrollTop = 0;
          syncPromptOutput(false);
          render();
        }
      };
      btnFull.onclick = () => {
        state.mode = "full";
        syncPromptOutput(true);
        render();
      };
      btnSplit.onclick = () => {
        state.mode = "split";
        syncPromptOutput(true);
        render();
      };
      btnView.onclick = () => {
        state.viewMode = state.viewMode === "grid" ? "list" : "grid";
        render();
      };
      btnRand.onclick = () => {
        const fobj = getCurrentFileObj();
        if (!fobj?.items?.length) return;
        const pick = fobj.items[Math.floor(Math.random() * fobj.items.length)];
        if (state.activeSlot === "accessories") {
          if (!state.selected.accessories.includes(pick.value)) state.selected.accessories.push(pick.value);
        } else {
          state.selected[state.activeSlot] = pick.value;
        }
        syncPromptOutput(true);
        render();
      };
      btnClear.onclick = () => {
        state.selected = structuredClone(defaultState.selected);
        state.slotStyle = structuredClone(defaultState.slotStyle);
        state.condition = "";
        state.customExtra = "";
        condSelect.value = "";
        condSelect.classList.remove("styled-active");
        extraInput.value = "";
        insightsEl.classList.remove("visible");
        btnInsights.classList.remove("active-toggle");
        syncPromptOutput(false);
        render();
      };
      btnReload.onclick = () => loadCatalog(true);
      btnPresets.onclick = () => openPresetsSheet("presets");
      btnInsights.onclick = () => toggleInsights();

      importInput.addEventListener("change", async () => {
        const file = importInput.files?.[0];
        if (!file) return;
        try {
          const parsed = JSON.parse(await file.text());
          applyStudioState(parsed.state || parsed, true);
        } catch (err) {
          showUiError("That file is not a valid Wardrobe Studio export.");
        } finally {
          importInput.value = "";
        }
      });

      searchInput.addEventListener("input", () => {
        searchQuery = searchInput.value;
        scrollEl.scrollTop = 0;
        render();
      });
      extraInput.addEventListener("input", () => {
        state.customExtra = extraInput.value;
        syncPromptOutput(true);
      });

      node.addDOMWidget("wardrobe_app", "custom", root, {
        serialize: false,
        hideOnZoom: false,
        getMinHeight: () => 420,
      });

      const origOnResize = node.onResize;
      node.onResize = function () {
        if (origOnResize) origOnResize.apply(this, arguments);
        syncRootHeight();
      };

      const origOnConfigure = node.onConfigure;
      node.onConfigure = function (info) {
        if (origOnConfigure) origOnConfigure.apply(this, arguments);
        if (info?.properties?._ws_state) {
          applyStudioState(info.properties._ws_state, false);
        }
      };

      syncPromptOutput(false);
      loadCatalog(false);
      loadModelsAndSettings();
      refreshPresetBadge();
      pollThumbStatus();
      return r;
    };
  },
});
