from flask import Flask, render_template_string, request
from modules.bed_no_repop import calc_bed_no_repop
from modules.bed_repop import calc_bed_repop
from modules.regimen_convert import convert_regimen
from modules.schedule_repair import repair_schedule

app = Flask(__name__)

BASE_HTML = """
<!doctype html>
<html lang="vi">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <meta name="theme-color" content="#14308f">
  <title>Accelerated Fractionation — LQ & BED Calculator</title>
  <link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>☢️</text></svg>">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  
  <!-- THÊM THƯ VIỆN VẼ ĐỒ THỊ CHART.JS -->
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  
  <script>
    (function () {
      try {
        var t = localStorage.getItem('theme');
        if (!t) { t = window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'; }
        document.documentElement.setAttribute('data-theme', t);
      } catch (e) {
        document.documentElement.setAttribute('data-theme', 'light');
      }
    })();
  </script>
  <script>
    window.MathJax = {
      tex: { inlineMath: [['$', '$'], ['\\\\(', '\\\\)']] }
    };
  </script>
  <script defer src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
  <style>
    /* ============ DESIGN TOKENS ============ */
    :root {
      --bg: #f3f5fb;
      --bg-glow-1: rgba(47, 91, 255, 0.10);
      --bg-glow-2: rgba(124, 92, 255, 0.08);
      --surface: #ffffff;
      --surface-2: #f7f9ff;
      --surface-3: #eef2fd;
      --border: #e2e8f4;
      --border-strong: #c9d3e8;
      --text: #18233d;
      --ink: #0b1b3a;
      --muted: #5a6a86;
      --primary: #2f5bff;
      --primary-soft: #eaf0ff;
      --warn-bg: #fff8e6;
      --warn-border: #f5a524;
      --warn-text: #7a4a05;
      --err-bg: #fff0f0;
      --err-border: #e5484d;
      --err-text: #992a2e;
      --input-bg: #ffffff;
      --code-bg: #eef2fb;
      --grad: linear-gradient(135deg, #2f5bff 0%, #7c5cff 100%);
      --shadow-md: 0 12px 32px -14px rgba(30, 50, 110, 0.28);
      --shadow-lg: 0 34px 70px -38px rgba(30, 50, 110, 0.45);
      --radius: 22px;
      color-scheme: light;
    }
    [data-theme="dark"] {
      --bg: #070b19;
      --bg-glow-1: rgba(47, 91, 255, 0.18);
      --bg-glow-2: rgba(124, 92, 255, 0.14);
      --surface: #0e1530;
      --surface-2: #121b3a;
      --surface-3: #18234a;
      --border: #1e2a52;
      --border-strong: #2c3c6e;
      --text: #dfe6f7;
      --ink: #f3f6ff;
      --muted: #93a1c2;
      --primary: #7b97ff;
      --primary-soft: #16224d;
      --warn-bg: rgba(245, 165, 36, 0.10);
      --warn-text: #f3d49b;
      --err-bg: rgba(229, 72, 77, 0.10);
      --err-text: #ffb4b6;
      --input-bg: #0a1128;
      --code-bg: #172146;
      --shadow-md: 0 14px 34px -14px rgba(0, 0, 0, 0.7);
      --shadow-lg: 0 34px 70px -34px rgba(0, 0, 0, 0.8);
      color-scheme: dark;
    }

    /* ============ BASE ============ */
    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; }
    body {
      margin: 0;
      position: relative;
      font-family: 'Be Vietnam Pro', system-ui, -apple-system, 'Segoe UI', sans-serif;
      font-size: 15px;
      line-height: 1.65;
      color: var(--text);
      background: var(--bg);
      -webkit-font-smoothing: antialiased;
      text-rendering: optimizeLegibility;
      transition: background-color 0.3s ease, color 0.3s ease;
    }
    body::before {
      content: "";
      position: fixed;
      inset: 0;
      z-index: -1;
      pointer-events: none;
      background:
        radial-gradient(900px 520px at 88% -4%, var(--bg-glow-1), transparent 60%),
        radial-gradient(760px 520px at -8% 42%, var(--bg-glow-2), transparent 60%);
    }
    ::selection { background: rgba(47, 91, 255, 0.28); }
    :focus-visible { outline: 3px solid rgba(47, 91, 255, 0.45); outline-offset: 2px; }
    strong { font-weight: 700; color: var(--ink); }
    mjx-container { color: inherit; }

    .progress {
      position: fixed;
      top: 0; left: 0;
      height: 3px;
      width: 0;
      z-index: 100;
      background: linear-gradient(90deg, #06b6d4, #2f5bff, #7c5cff);
    }

    /* ============ HERO ============ */
    header.hero {
      position: relative;
      overflow: hidden;
      color: #fff;
      padding: 46px 20px 92px;
      background:
        radial-gradient(620px 320px at 82% 0%, rgba(124, 92, 255, 0.55), transparent 60%),
        radial-gradient(520px 320px at 8% 120%, rgba(6, 182, 212, 0.35), transparent 60%),
        linear-gradient(135deg, #0a1a40 0%, #14308f 55%, #2a3fd1 100%);
    }
    header.hero::before {
      content: "";
      position: absolute;
      inset: 0;
      background-image:
        linear-gradient(rgba(255, 255, 255, 0.06) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255, 255, 255, 0.06) 1px, transparent 1px);
      background-size: 44px 44px;
      -webkit-mask-image: radial-gradient(ellipse at 70% 30%, #000 8%, transparent 70%);
      mask-image: radial-gradient(ellipse at 70% 30%, #000 8%, transparent 70%);
    }
    .header-inner {
      position: relative;
      max-width: 1120px;
      margin: 0 auto;
      display: grid;
      grid-template-columns: minmax(0, 1.3fr) minmax(0, 0.7fr);
      gap: 36px;
      align-items: center;
    }
    .badge {
      display: inline-flex;
      align-items: center;
      gap: 9px;
      background: rgba(255, 255, 255, 0.10);
      border: 1px solid rgba(255, 255, 255, 0.24);
      -webkit-backdrop-filter: blur(8px);
      backdrop-filter: blur(8px);
      padding: 6px 14px;
      border-radius: 999px;
      font-size: 11.5px;
      font-weight: 700;
      letter-spacing: 0.08em;
    }
    .badge::before {
      content: "";
      width: 8px; height: 8px;
      border-radius: 50%;
      background: #34d399;
      animation: pulse 1.8s ease-out infinite;
    }
    header.hero h1 {
      margin: 18px 0 14px;
      font-size: clamp(26px, 3.6vw, 40px);
      line-height: 1.16;
      font-weight: 800;
      letter-spacing: -0.02em;
    }
    header.hero h1 .hl {
      background: linear-gradient(90deg, #a5f3fc, #c4b5fd 70%, #f5d0fe);
      -webkit-background-clip: text;
      background-clip: text;
      -webkit-text-fill-color: transparent;
      color: transparent;
    }
    header.hero p {
      margin: 0;
      max-width: 60ch;
      font-size: 16px;
      line-height: 1.65;
      color: rgba(226, 234, 255, 0.84);
    }
    .hero-art {
      justify-self: end;
      width: 100%;
      max-width: 380px;
      filter: drop-shadow(0 18px 40px rgba(10, 20, 80, 0.5));
    }
    .hero-art .curve {
      stroke-dasharray: 1;
      stroke-dashoffset: 1;
      animation: draw 2.2s cubic-bezier(0.4, 0, 0.2, 1) forwards;
    }
    .hero-art .curve.c2 { animation-delay: 0.35s; }
    .hero-art .curve.c3 { animation-delay: 0.7s; }
    .hero-art .dot { opacity: 0; animation: fadein 0.6s ease forwards; }
    .hero-art .dot.d1 { animation-delay: 2.2s; }
    .hero-art .dot.d2 { animation-delay: 2.5s; }
    .hero-art .dot.d3 { animation-delay: 2.8s; }

    .theme-toggle {
      position: absolute;
      top: -28px;
      right: 0;
      width: 42px; height: 42px;
      display: grid;
      place-items: center;
      border-radius: 50%;
      border: 1px solid rgba(255, 255, 255, 0.28);
      background: rgba(255, 255, 255, 0.10);
      -webkit-backdrop-filter: blur(8px);
      backdrop-filter: blur(8px);
      color: #fff;
      cursor: pointer;
      transition: transform 0.25s ease, background 0.25s ease;
    }
    .theme-toggle:hover { background: rgba(255, 255, 255, 0.22); transform: rotate(18deg) scale(1.06); }
    .theme-toggle svg { width: 19px; height: 19px; }
    .theme-toggle .sun { display: none; }
    [data-theme="dark"] .theme-toggle .sun { display: block; }
    [data-theme="dark"] .theme-toggle .moon { display: none; }

    /* ============ NAV ============ */
    .nav-wrap {
      position: sticky;
      top: 12px;
      z-index: 50;
      max-width: 1120px;
      margin: -36px auto 0;
      padding: 0 20px;
    }
    nav {
      display: flex;
      gap: 4px;
      padding: 6px;
      border-radius: 18px;
      border: 1px solid var(--border);
      background: var(--surface);
      background: color-mix(in srgb, var(--surface) 84%, transparent);
      -webkit-backdrop-filter: saturate(180%) blur(16px);
      backdrop-filter: saturate(180%) blur(16px);
      box-shadow: var(--shadow-md);
      
      /* FIX THANH TRƯỢT THỦ CÔNG */
      overflow-x: auto;
      cursor: grab;
      scrollbar-width: thin;
      scrollbar-color: var(--border-strong) transparent;
    }
    nav:active { cursor: grabbing; }
    nav::-webkit-scrollbar { height: 6px; }
    nav::-webkit-scrollbar-track { background: transparent; }
    nav::-webkit-scrollbar-thumb { background: var(--border-strong); border-radius: 10px; }
    nav::-webkit-scrollbar-thumb:hover { background: var(--muted); }
    
    nav a {
      flex: 0 0 auto;
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 10px 15px;
      border-radius: 13px;
      white-space: nowrap;
      text-decoration: none;
      font-size: 13.5px;
      font-weight: 600;
      color: var(--muted);
      transition: background 0.2s ease, color 0.2s ease, transform 0.2s ease, box-shadow 0.2s ease;
    }
    nav a svg { width: 16px; height: 16px; flex: none; }
    nav a:hover { background: var(--primary-soft); color: var(--primary); }
    nav a.active {
      background: var(--grad);
      color: #fff;
      box-shadow: 0 8px 18px -8px rgba(47, 91, 255, 0.75);
    }

    /* ============ LAYOUT / CARD ============ */
    .container { max-width: 1120px; margin: 0 auto; padding: 22px 20px 56px; }
    .card {
      position: relative;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 36px 38px 40px;
      box-shadow: var(--shadow-lg);
      overflow-wrap: break-word;
      animation: rise 0.6s cubic-bezier(0.2, 0.7, 0.2, 1) both;
    }
    .card::before {
      content: "";
      position: absolute;
      top: -1px; left: 38px; right: 38px;
      height: 3px;
      border-radius: 0 0 6px 6px;
      background: var(--grad);
    }
    .card-header { margin-bottom: 28px; }
    .card-header h2 {
      margin: 0;
      font-size: clamp(21px, 2.5vw, 28px);
      line-height: 1.25;
      font-weight: 800;
      letter-spacing: -0.015em;
      color: var(--ink);
    }
    .subtitle {
      margin: 14px 0 0;
      padding: 13px 18px;
      font-size: 14.5px;
      color: var(--muted);
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-left: 3px solid var(--primary);
      border-radius: 6px 14px 14px 6px;
    }
    .card p { margin: 0 0 12px; }
    .card-header + p { font-size: 15.5px; }
    .card > h4 {
      margin: 30px 0 12px !important;
      font-size: 16px;
      font-weight: 700;
      color: var(--ink) !important;
    }

    .grid-2, .grid-3 { display: grid; gap: 18px; }
    .grid-2 { grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); }
    .grid-3 { grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); }

    /* ============ PANELS ============ */
    .sub-panel {
      position: relative;
      padding: 22px 22px 20px;
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-radius: 18px;
      transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
    }
    .sub-panel::before {
      content: "";
      position: absolute;
      top: -1px; left: 22px;
      width: 44px; height: 3px;
      border-radius: 0 0 4px 4px;
      background: rgb(var(--pc, 47, 91, 255));
    }
    .sub-panel:hover { transform: translateY(-3px); box-shadow: var(--shadow-md); border-color: var(--border-strong); }
    .sub-panel:has(input):hover { transform: none; }
    .sub-panel h4 {
      display: flex;
      align-items: center;
      gap: 10px;
      margin: 0 0 16px;
      padding-bottom: 12px;
      font-size: 15px;
      font-weight: 700;
      color: var(--ink);
      border-bottom: 1px dashed var(--border-strong);
    }
    .sub-panel h4::before {
      content: "";
      flex: none;
      width: 9px; height: 9px;
      border-radius: 50%;
      background: rgb(var(--pc, 47, 91, 255));
      box-shadow: 0 0 0 4px rgba(var(--pc, 47, 91, 255), 0.18);
    }
    .sub-panel p { color: var(--muted); }
    .grid-2 > .sub-panel:nth-child(1), .grid-3 > .sub-panel:nth-child(1) { --pc: 47, 91, 255; }
    .grid-2 > .sub-panel:nth-child(2), .grid-3 > .sub-panel:nth-child(2) { --pc: 6, 182, 212; }
    .grid-2 > .sub-panel:nth-child(3), .grid-3 > .sub-panel:nth-child(3) { --pc: 124, 92, 255; }
    .grid-2 > .sub-panel:nth-child(4), .grid-3 > .sub-panel:nth-child(4) { --pc: 16, 185, 129; }

    /* ============ FORM ============ */
    .field { margin-bottom: 15px; }
    .field:last-child { margin-bottom: 0; }
    label {
      display: block;
      margin-bottom: 7px;
      font-size: 12.8px;
      font-weight: 600;
      letter-spacing: 0.01em;
      color: var(--muted);
    }
    input {
      width: 100%;
      height: 46px;
      padding: 10px 14px;
      border: 1.5px solid var(--border-strong);
      border-radius: 12px;
      background: var(--input-bg);
      color: var(--text);
      font-family: 'JetBrains Mono', ui-monospace, 'SF Mono', Menlo, monospace;
      font-size: 14.5px;
      font-weight: 500;
      font-variant-numeric: tabular-nums;
      transition: border-color 0.2s ease, box-shadow 0.2s ease, background 0.2s ease;
    }
    input:hover { border-color: var(--primary); }
    input:focus {
      outline: none;
      border-color: var(--primary);
      box-shadow: 0 0 0 4px rgba(47, 91, 255, 0.16);
    }

    .btn-row { display: flex; flex-wrap: wrap; align-items: center; gap: 12px; margin-top: 26px; }
    button.btn-primary {
      position: relative;
      display: inline-flex;
      align-items: center;
      gap: 10px;
      padding: 14px 26px;
      border: none;
      border-radius: 14px;
      background: var(--grad);
      color: #fff;
      font-family: inherit;
      font-size: 14.5px;
      font-weight: 700;
      cursor: pointer;
      box-shadow: 0 14px 28px -12px rgba(47, 91, 255, 0.8), inset 0 1px 0 rgba(255, 255, 255, 0.28);
      transition: transform 0.2s ease, box-shadow 0.2s ease, filter 0.2s ease;
    }
    button.btn-primary::after { content: "→"; font-size: 16px; transition: transform 0.2s ease; }
    button.btn-primary:hover {
      transform: translateY(-2px);
      filter: brightness(1.07);
      box-shadow: 0 20px 34px -12px rgba(47, 91, 255, 0.85), inset 0 1px 0 rgba(255, 255, 255, 0.28);
    }
    button.btn-primary:hover::after { transform: translateX(4px); }
    button.btn-primary:active { transform: translateY(0); }
    button.btn-primary.loading { pointer-events: none; opacity: 0.88; }
    button.btn-primary.loading::after {
      content: "";
      width: 16px; height: 16px;
      border: 2px solid rgba(255, 255, 255, 0.4);
      border-top-color: #fff;
      border-radius: 50%;
      animation: spin 0.7s linear infinite;
    }
    a.btn-secondary {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 12.5px 18px;
      border: 1.5px solid var(--border-strong);
      border-radius: 14px;
      color: var(--muted);
      font-size: 13.5px;
      font-weight: 600;
      text-decoration: none;
      transition: all 0.2s ease;
    }
    a.btn-secondary::before { content: "↺"; font-size: 16px; transition: transform 0.4s ease; }
    a.btn-secondary:hover { color: var(--primary); border-color: var(--primary); background: var(--primary-soft); }
    a.btn-secondary:hover::before { transform: rotate(-180deg); }

    /* ============ RESULTS ============ */
    .result-section { position: relative; margin-top: 36px; padding-top: 32px; scroll-margin-top: 96px; }
    .result-section::before {
      content: "";
      position: absolute;
      top: 0; left: 0; right: 0;
      height: 1px;
      background: linear-gradient(90deg, transparent, var(--border-strong), transparent);
    }
    .result-section > :not(.kpi-grid) { animation: rise 0.6s cubic-bezier(0.2, 0.7, 0.2, 1) both; }
    .result-section > :nth-child(3) { animation-delay: 0.10s; }
    .result-section > :nth-child(4) { animation-delay: 0.18s; }
    .result-section > :nth-child(5) { animation-delay: 0.26s; }

    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 14px;
      margin-bottom: 24px;
    }
    .kpi {
      --k: 47, 91, 255;
      position: relative;
      overflow: hidden;
      padding: 20px 20px 18px;
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-radius: 18px;
      transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
      animation: rise 0.6s cubic-bezier(0.2, 0.7, 0.2, 1) both;
    }
    .kpi:nth-child(2) { --k: 6, 182, 212; animation-delay: 0.08s; }
    .kpi:nth-child(3) { --k: 124, 92, 255; animation-delay: 0.16s; }
    .kpi:nth-child(4) { --k: 16, 185, 129; animation-delay: 0.24s; }
    .kpi::before {
      content: "";
      position: absolute;
      top: 0; left: 0; right: 0;
      height: 3px;
      background: linear-gradient(90deg, rgb(var(--k)), transparent);
    }
    .kpi::after {
      content: "";
      position: absolute;
      top: -34px; right: -34px;
      width: 120px; height: 120px;
      border-radius: 50%;
      background: radial-gradient(circle, rgba(var(--k), 0.22), transparent 70%);
      pointer-events: none;
    }
    .kpi:hover { transform: translateY(-3px); box-shadow: var(--shadow-md); border-color: rgba(var(--k), 0.45); }
    .kpi .kpi-label {
      position: relative;
      font-size: 11.5px;
      font-weight: 700;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      color: var(--muted);
    }
    .kpi .kpi-label mjx-container { font-size: 115% !important; }
    .kpi .kpi-value {
      position: relative;
      margin-top: 10px;
      line-height: 1.1;
      font-weight: 800;
      color: var(--ink);
      font-size: 28px;
      letter-spacing: -0.02em;
    }
    .kpi .kpi-value .num { font-variant-numeric: tabular-nums; }
    .kpi .kpi-value .unit {
      margin-left: 6px;
      font-size: 14px;
      font-weight: 600;
      letter-spacing: 0;
      color: rgb(var(--k));
    }

    /* ============ TABLES ============ */
    .table-wrap {
      margin-top: 16px;
      overflow-x: auto;
      border: 1px solid var(--border);
      border-radius: 16px;
      background: var(--surface);
    }
    table { width: 100%; min-width: 560px; margin-top: 12px; border-collapse: separate; border-spacing: 0; font-size: 14px; }
    .table-wrap table { margin-top: 0; }
    th, td { padding: 14px 18px; text-align: left; vertical-align: middle; border-bottom: 1px solid var(--border); }
    th {
      background: var(--surface-3);
      color: var(--ink);
      font-size: 13px;
      font-weight: 700;
    }
    td:first-child { font-weight: 600; color: var(--ink); }
    tr:last-child td { border-bottom: none; }
    tr:hover td { background: var(--surface-2); }
    td strong { color: var(--primary); }

    /* ============ FORMULA / NOTE / ERROR ============ */
    .formula-box {
      margin-top: 20px;
      padding: 20px 24px;
      font-size: 14px;
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-radius: 18px;
    }
    .formula-box h4 {
      display: flex;
      align-items: center;
      gap: 10px;
      margin: 0 0 14px;
      font-size: 14.5px;
      font-weight: 700;
      color: var(--ink);
    }
    .formula-box h4::before {
      content: "ƒ";
      flex: none;
      width: 26px; height: 26px;
      display: grid;
      place-items: center;
      border-radius: 8px;
      background: var(--grad);
      color: #fff;
      font: italic 700 15px/1 Georgia, 'Times New Roman', serif;
    }
    .formula-box ul { display: grid; gap: 12px; margin: 0; padding: 0; list-style: none; }
    .formula-box li { position: relative; padding-left: 24px; }
    .formula-box li::before {
      content: "";
      position: absolute;
      left: 4px; top: 0.7em;
      width: 8px; height: 8px;
      border-radius: 50%;
      background: var(--grad);
    }
    code {
      display: inline;
      padding: 3px 9px;
      border: 1px solid var(--border);
      border-radius: 8px;
      background: var(--code-bg);
      color: var(--ink);
      font-family: 'JetBrains Mono', ui-monospace, Menlo, monospace;
      font-size: 12.8px;
      white-space: normal;
      overflow-wrap: anywhere;
    }
    .note, .error-box {
      position: relative;
      margin-top: 20px;
      padding: 16px 20px 16px 56px;
      font-size: 14px;
      border-radius: 16px;
    }
    .note::before, .error-box::before {
      position: absolute;
      left: 18px; top: 16px;
      width: 25px; height: 25px;
      border-radius: 50%;
      color: #fff;
      text-align: center;
      font: 700 14px/25px Georgia, 'Times New Roman', serif;
    }
    .note {
      background: var(--warn-bg);
      border: 1px solid rgba(245, 165, 36, 0.35);
      border-left: 4px solid var(--warn-border);
      color: var(--warn-text);
    }
    .note::before { content: "i"; font-style: italic; background: var(--warn-border); }
    .note strong { color: inherit; }
    .error-box {
      background: var(--err-bg);
      border: 1px solid rgba(229, 72, 77, 0.35);
      border-left: 4px solid var(--err-border);
      color: var(--err-text);
      scroll-margin-top: 96px;
      animation: rise 0.5s cubic-bezier(0.2, 0.7, 0.2, 1) both;
    }
    .error-box::before { content: "!"; background: var(--err-border); }
    .error-box strong { color: inherit; }

    /* ============ FOOTER ============ */
    footer {
      max-width: 1120px;
      margin: 0 auto;
      padding: 0 20px 40px;
      text-align: center;
      font-size: 12.8px;
      color: var(--muted);
    }
    footer .foot {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 12px;
      padding-top: 26px;
      border-top: 1px solid var(--border);
    }
    footer .mark { width: 30px; height: 30px; opacity: 0.9; }

    /* ============ KEYFRAMES ============ */
    @keyframes rise { from { opacity: 0; transform: translateY(16px); } to { opacity: 1; transform: none; } }
    @keyframes fadein { to { opacity: 1; } }
    @keyframes draw { to { stroke-dashoffset: 0; } }
    @keyframes spin { to { transform: rotate(360deg); } }
    @keyframes pulse {
      0% { box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.65); }
      100% { box-shadow: 0 0 0 10px rgba(52, 211, 153, 0); }
    }

    /* ============ RESPONSIVE ============ */
    @media (max-width: 860px) {
      .header-inner { grid-template-columns: 1fr; }
      .hero-art { display: none; }
      header.hero { padding-bottom: 84px; }
    }
    @media (max-width: 640px) {
      .container { padding: 18px 12px 40px; }
      .nav-wrap { padding: 0 12px; }
      .card { padding: 26px 18px 30px; border-radius: 18px; }
      .card::before { left: 18px; right: 18px; }
      .theme-toggle { top: -30px; }
      .kpi .kpi-value { font-size: 25px; }
      button.btn-primary, a.btn-secondary { width: 100%; justify-content: center; }
    }
    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after { animation: none !important; transition: none !important; scroll-behavior: auto !important; }
      .hero-art .curve { stroke-dashoffset: 0; }
      .hero-art .dot { opacity: 1; }
    }
    @media print {
      .progress, .nav-wrap, .theme-toggle, .btn-row, .hero-art { display: none !important; }
      header.hero { padding: 16px 20px; background: #14308f !important; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
      body::before { display: none; }
      .card { box-shadow: none; animation: none; }
    }
  </style>
</head>
<body>
  <div class="progress" id="progress"></div>

  <header class="hero">
    <div class="header-inner">
      <button class="theme-toggle" id="themeToggle" type="button" aria-label="Chuyển giao diện sáng / tối" title="Sáng / Tối">
        <svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>
        <svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>
      </button>

      <div>
        <div class="badge">RADIOBIOLOGY · LINEAR-QUADRATIC MODEL & BED</div>
        <h1>Phân liều tăng tốc <span class="hl">(Accelerated Fractionation)</span> & Mô hình hóa BED</h1>
        <p>Hệ thống tính toán Liều hiệu dụng sinh học, Chuyển đổi phác đồ và Sửa sai phân liều trong xạ trị</p>
      </div>

      <svg class="hero-art" viewBox="0 0 380 270" fill="none" aria-hidden="true">
        <defs>
          <linearGradient id="gA" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#7dd3fc"/><stop offset="1" stop-color="#a5b4fc"/></linearGradient>
          <linearGradient id="gB" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5eead4"/><stop offset="1" stop-color="#7dd3fc"/></linearGradient>
          <linearGradient id="gC" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#c4b5fd"/><stop offset="1" stop-color="#f0abfc"/></linearGradient>
          <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
            <feGaussianBlur stdDeviation="3" result="b"/>
            <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
          </filter>
        </defs>
        <rect x="14" y="8" width="352" height="248" rx="22" fill="#ffffff" fill-opacity="0.06" stroke="#ffffff" stroke-opacity="0.18"/>
        <g stroke="#ffffff" stroke-opacity="0.10">
          <path d="M34 62H350M34 102H350M34 142H350M34 182H350M34 222H350"/>
          <path d="M94 24V236M154 24V236M214 24V236M274 24V236M334 24V236"/>
        </g>
        <path d="M34 22V236H362" stroke="#ffffff" stroke-opacity="0.45" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
        <path class="curve c1" pathLength="1" d="M34 44C100 46 140 96 190 160S260 226 330 234" stroke="url(#gA)" stroke-width="3.2" stroke-linecap="round" filter="url(#glow)"/>
        <path class="curve c2" pathLength="1" d="M34 44C120 48 180 90 236 142S310 200 350 210" stroke="url(#gB)" stroke-width="3.2" stroke-linecap="round" filter="url(#glow)"/>
        <path class="curve c3" pathLength="1" d="M34 44C90 48 118 120 146 186S170 228 190 236" stroke="url(#gC)" stroke-width="3.2" stroke-linecap="round" filter="url(#glow)"/>
        <circle class="dot d1" cx="330" cy="234" r="5" fill="#a5b4fc"/>
        <circle class="dot d2" cx="350" cy="210" r="5" fill="#7dd3fc"/>
        <circle class="dot d3" cx="190" cy="236" r="5" fill="#f0abfc"/>
        <circle cx="34" cy="44" r="5" fill="#ffffff"/>
      </svg>
    </div>
  </header>

  <div class="nav-wrap">
    <nav id="mainNav">
      <a href="/" class="{{ 'active' if active_page == 'home' else '' }}">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect width="7" height="9" x="3" y="3" rx="1"/><rect width="7" height="5" x="14" y="3" rx="1"/><rect width="7" height="9" x="14" y="12" rx="1"/><rect width="7" height="5" x="3" y="16" rx="1"/></svg>
        Tổng quan & Lý thuyết
      </a>
      <a href="/module1" class="{{ 'active' if active_page == 'm1' else '' }}">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect width="16" height="20" x="4" y="2" rx="2"/><line x1="8" x2="16" y1="6" y2="6"/><path d="M16 10h.01M12 10h.01M8 10h.01M12 14h.01M8 14h.01M12 18h.01M8 18h.01M16 14v4"/></svg>
        Module 1: BED (Không tái sinh)
      </a>
      <a href="/module2" class="{{ 'active' if active_page == 'm2' else '' }}">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.49 12H2"/></svg>
        Module 2: BED (Có tái sinh)
      </a>
      <a href="/module3" class="{{ 'active' if active_page == 'm3' else '' }}">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 3 4 7l4 4"/><path d="M4 7h16"/><path d="m16 21 4-4-4-4"/><path d="M20 17H4"/></svg>
        Module 3: Chuyển đổi phác đồ
      </a>
      <a href="/module4" class="{{ 'active' if active_page == 'm4' else '' }}">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="21" x2="14" y1="4" y2="4"/><line x1="10" x2="3" y1="4" y2="4"/><line x1="21" x2="12" y1="12" y2="12"/><line x1="8" x2="3" y1="12" y2="12"/><line x1="21" x2="16" y1="20" y2="20"/><line x1="12" x2="3" y1="20" y2="20"/><line x1="14" x2="14" y1="2" y2="6"/><line x1="8" x2="8" y1="10" y2="14"/><line x1="16" x2="16" y1="18" y2="22"/></svg>
        Module 4: Sửa sai phân liều
      </a>
      <a href="/references" class="{{ 'active' if active_page == 'ref' else '' }}">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 7v14"/><path d="M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z"/></svg>
        Công thức & Tham số
      </a>
    </nav>
  </div>

  <div class="container">
    <div class="card">
      {{ content | safe }}
    </div>
  </div>

  <footer>
    <div class="foot">
      <svg class="mark" viewBox="0 0 32 32" fill="none" aria-hidden="true">
        <rect width="32" height="32" rx="9" fill="#2f5bff"/>
        <path d="M6 9C13 10 17 16 20 23S26 25 27 25" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>
        <circle cx="6" cy="9" r="2.4" fill="#fff"/>
      </svg>
      <span>Công cụ mô phỏng học thuật môn Sinh học Bức xạ — Khoa Vật lý – Vật lý Kỹ thuật (Chuyên ngành Vật lý Y khoa)</span>
    </div>
  </footer>

  <script>
    (function () {
      var d = document;
      var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

      /* Chuyển giao diện sáng / tối */
      var tg = d.getElementById('themeToggle');
      if (tg) {
        tg.addEventListener('click', function () {
          var root = d.documentElement;
          var next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
          root.setAttribute('data-theme', next);
          try { localStorage.setItem('theme', next); } catch (e) {}

          /* Đồng bộ màu chữ và lưới của biểu đồ Chart.js khi đổi sáng/tối */
          if (window.Chart && Chart.instances) {
            var isDark = next === 'dark';
            var textColor = isDark ? '#dfe6f7' : '#18233d';
            var gridColor = isDark ? '#1e2a52' : '#e2e8f4';
            Object.values(Chart.instances).forEach(function (ch) {
              if (ch.options.scales && ch.options.scales.x && ch.options.scales.x.ticks) {
                ch.options.scales.x.ticks.color = textColor;
              }
              if (ch.options.scales && ch.options.scales.y) {
                if (ch.options.scales.y.ticks) { ch.options.scales.y.ticks.color = textColor; }
                if (ch.options.scales.y.grid) { ch.options.scales.y.grid.color = gridColor; }
              }
              if (ch.options.plugins && ch.options.plugins.legend && ch.options.plugins.legend.labels) {
                ch.options.plugins.legend.labels.color = textColor;
              }
              ch.update();
            });
          }
        });
      }

      /* Thanh tiến trình cuộn */
      var bar = d.getElementById('progress');
      function onScroll() {
        var h = d.documentElement;
        var max = h.scrollHeight - h.clientHeight;
        bar.style.width = (max > 0 ? (h.scrollTop / max) * 100 : 0) + '%';
      }
      window.addEventListener('scroll', onScroll, { passive: true });
      onScroll();

      /* Cuộn thanh menu tới mục đang chọn (mobile) */
      var navEl = d.getElementById('mainNav');
      var act = navEl && navEl.querySelector('a.active');
      if (act) { navEl.scrollLeft = Math.max(0, act.offsetLeft - 24); }

      /* FIX: Kéo thanh menu thủ công bằng chuột */
      if (navEl) {
        var isDown = false;
        var startX;
        var scrollLeft;
        navEl.addEventListener('mousedown', function(e) {
          isDown = true;
          startX = e.pageX - navEl.offsetLeft;
          scrollLeft = navEl.scrollLeft;
        });
        navEl.addEventListener('mouseleave', function() {
          isDown = false;
        });
        navEl.addEventListener('mouseup', function() {
          isDown = false;
        });
        navEl.addEventListener('mousemove', function(e) {
          if (!isDown) return;
          e.preventDefault();
          var x = e.pageX - navEl.offsetLeft;
          var walk = (x - startX) * 2;
          navEl.scrollLeft = scrollLeft - walk;
        });
      }

      /* Bọc bảng để cuộn ngang trên màn hình nhỏ */
      d.querySelectorAll('.card table').forEach(function (t) {
        var w = d.createElement('div');
        w.className = 'table-wrap';
        t.parentNode.insertBefore(w, t);
        w.appendChild(t);
      });

      /* Hiệu ứng đếm số cho các ô KPI */
      d.querySelectorAll('.kpi-value').forEach(function (el, idx) {
        var txt = el.textContent.trim();
        var m = txt.match(/^(-?[0-9]+(?:[.][0-9]+)?)([^]*)$/);
        if (!m) { return; }
        var numStr = m[1];
        var target = parseFloat(numStr);
        var dec = (numStr.split('.')[1] || '').length;
        el.textContent = '';
        var n = d.createElement('span');
        n.className = 'num';
        n.textContent = numStr;
        var u = d.createElement('span');
        u.className = 'unit';
        u.textContent = m[2].trim();
        el.appendChild(n);
        el.appendChild(u);
        if (reduce || !isFinite(target)) { return; }
        var start = null;
        var dur = 900;
        function step(ts) {
          if (start === null) { start = ts; }
          var p = Math.min((ts - start) / dur, 1);
          var e = 1 - Math.pow(1 - p, 3);
          n.textContent = (target * e).toFixed(dec);
          if (p < 1) { requestAnimationFrame(step); } else { n.textContent = numStr; }
        }
        n.textContent = (0).toFixed(dec);
        setTimeout(function () { requestAnimationFrame(step); }, 150 + idx * 90);
      });

      /* Trạng thái đang tính khi gửi form */
      d.querySelectorAll('form').forEach(function (f) {
        f.addEventListener('submit', function () {
          var b = f.querySelector('button[type=submit]');
          if (b) { b.classList.add('loading'); }
        });
      });
      window.addEventListener('pageshow', function () {
        d.querySelectorAll('button.loading').forEach(function (b) { b.classList.remove('loading'); });
      });

      /* Tự cuộn tới kết quả sau khi tính */
      var target = d.querySelector('.result-section') || d.querySelector('.error-box');
      var navEntry = window.performance && performance.getEntriesByType ? performance.getEntriesByType('navigation')[0] : null;
      var navType = navEntry ? navEntry.type : 'navigate';
      if (target && !reduce && navType === 'navigate') {
        setTimeout(function () { target.scrollIntoView({ behavior: 'smooth', block: 'start' }); }, 400);
      }
    })();
  </script>
</body>
</html>
"""


@app.route("/")
@app.route("/home")
def home():
    content = """
    <div class="card-header">
      <h2>Tổng quan đề tài & Khung liên kết 4 Modules</h2>
      <p class="subtitle">Mô hình hóa tác dụng sinh học của phân liều xạ trị dựa trên phương trình Tuyến tính – Bậc hai (LQ)</p>
    </div>

    <p>
      Trong xạ trị, cùng một tổng liều vật lý $D = n \\cdot d$ nhưng thay đổi số phân liều $n$, liều mỗi phân liều $d$ và tổng thời gian điều trị $T$
      sẽ tạo ra đáp ứng sinh học khác nhau trên <strong>mô bướu</strong> và <strong>mô lành</strong>. Website triển khai 4 module tính toán thống nhất theo bài giảng và y văn Sinh học bức xạ:
    </p>

    <div class="grid-2" style="margin-top:16px;">
      <div class="sub-panel">
        <h4>Module 1 · BED không tính đến tái sinh</h4>
        <p style="margin:0;font-size:13.5px;">Tính đồng thời $\\text{BED}$ và $\\text{EQD2}$ cho mô bướu, mô lành đáp ứng sớm và mô lành đáp ứng muộn theo công thức $\\text{BED} = nd\\left(1 + \\frac{d}{\\alpha/\\beta}\\right)$.</p>
      </div>
      <div class="sub-panel">
        <h4>Module 2 · BED có tính đến tái sinh</h4>
        <p style="margin:0;font-size:13.5px;">Hiệu chỉnh yếu tố thời gian xạ $T$, thời gian trì hoãn $T_{\\text{trì hoãn}}$ và hệ số tái sinh $K$: $\\text{BED} = \\text{BED}_0 - K\\max(0, T - T_{\\text{trì hoãn}})$.</p>
      </div>
      <div class="sub-panel">
        <h4>Module 3 · Chuyển đổi phác đồ điều trị</h4>
        <p style="margin:0;font-size:13.5px;">Chuyển đổi giữa các mức phân liều theo nguyên tắc $\\text{BED}_1 = \\text{BED}_2$, hiển thị cả số phân liều lý thuyết và phương án làm tròn nguyên.</p>
      </div>
      <div class="sub-panel">
        <h4>Module 4 · Sửa sai phân liều</h4>
        <p style="margin:0;font-size:13.5px;">Xác định tổng liều còn lại $D_c = D_p - D_e$, liều hiệu chỉnh $d_c = \\frac{D_p d_p - D_e d_e}{D_p - D_e}$ và số phân liều hiệu chỉnh $n_c$.</p>
      </div>
    </div>

    <div class="formula-box">
      <h4>Nền tảng sinh học & toán học cốt lõi</h4>
      <ul>
        <li><strong>5 chữ R trong sinh học xạ trị:</strong> <em>Repair</em> (sửa chữa), <em>Redistribution</em> (tái phân bố chu kỳ tế bào), <em>Reoxygenation</em> (tái oxy hóa), <em>Repopulation</em> (tái sinh), <em>Radiosensitivity</em> (độ nhạy xạ nội tại).</li>
        <li><strong>Tỷ lệ sống sót tế bào (LQ):</strong> $S(D) = e^{-(\\alpha D + \\beta D^2)}$, với $n$ phân liều bằng nhau: $S_n = e^{-n(\\alpha d + \\beta d^2)}$.</li>
        <li><strong>Liều hiệu dụng sinh học:</strong> $\\text{BED} = -\\frac{\\ln S}{\\alpha} = nd\\left(1 + \\frac{d}{\\alpha/\\beta}\\right)$.</li>
      </ul>
    </div>

    <div class="note">
      <strong>Lưu ý phạm vi học thuật:</strong> Công cụ được xây dựng phục vụ học tập, kiểm chứng bài toán và nghiên cứu mô hình sinh học bức xạ; không dùng để kê đơn hay quyết định điều trị lâm sàng.
    </div>
    """
    return render_template_string(BASE_HTML, content=content, active_page="home")


@app.route("/references")
def references():
    content = """
    <div class="card-header">
      <h2>Hệ thống công thức, Bảng tham số & Tài liệu tham khảo</h2>
      <p class="subtitle">Chuẩn hóa ký hiệu theo bài giảng trên lớp, Hall & Giaccia và Basic Clinical Radiobiology</p>
    </div>

    <table>
      <tr>
        <th>Module / Đại lượng</th>
        <th>Phương trình toán học</th>
        <th>Ký hiệu & Đơn vị</th>
      </tr>
      <tr>
        <td>BED cơ bản (Module 1)</td>
        <td>$\\text{BED} = nd\\left(1 + \\frac{d}{\\alpha/\\beta}\\right)$</td>
        <td>$n$: số phân liều; $d$: liều/phân liều (Gy); $\\alpha/\\beta$ (Gy)</td>
      </tr>
      <tr>
        <td>Liều tương đương 2 Gy</td>
        <td>$\\text{EQD2} = D \\cdot \\frac{d + \\alpha/\\beta}{2 + \\alpha/\\beta}$</td>
        <td>$D = n \\cdot d$: tổng liều vật lý (Gy)</td>
      </tr>
      <tr>
        <td>BED có tái sinh (Module 2)</td>
        <td>$\\text{BED} = \\text{BED}_0 - K \\cdot \\max(0, T - T_{\\text{trì hoãn}})$</td>
        <td>$T, T_{\\text{trì hoãn}}$ (ngày); $K$ (Gy/ngày)</td>
      </tr>
      <tr>
        <td>Chuyển đổi phác đồ (Module 3)</td>
        <td>$n_1 d_1\\left(1 + \\frac{d_1}{\\alpha/\\beta}\\right) = n_2 d_2\\left(1 + \\frac{d_2}{\\alpha/\\beta}\\right)$</td>
        <td>$n_2$ làm tròn số nguyên và kiểm tra lại $\\text{BED}_2$</td>
      </tr>
      <tr>
        <td>Sửa sai phân liều (Module 4)</td>
        <td>$D_c = D_p - D_e \\quad ; \\quad d_c = \\frac{D_p d_p - D_e d_e}{D_p - D_e}$</td>
        <td>$p$: kế hoạch; $e$: xạ sai; $c$: hiệu chỉnh; $n_c = D_c / d_c$</td>
      </tr>
    </table>

    <h4 style="margin-top:20px;margin-bottom:8px;color:#0f294a;">Bảng tham số minh họa & nguyên tắc kiểm soát học thuật</h4>
    <table>
      <tr>
        <th>Đối tượng mô / Endpoint</th>
        <th>Giá trị $\\alpha/\\beta$ minh họa</th>
        <th>Đặc điểm sinh học cần lưu ý</th>
      </tr>
      <tr>
        <td>Mô bướu (đáp ứng sớm)</td>
        <td>$10\\text{ Gy}$ (hoặc $4\\text{–}4{,}5\\text{ Gy}$ với u vú)</td>
        <td>Có thể xuất hiện tái sinh nhanh sau thời gian trễ $T_{\\text{trì hoãn}} \\approx 21\\text{–}28\\text{ ngày}$</td>
      </tr>
      <tr>
        <td>Mô lành đáp ứng sớm</td>
        <td>$10\\text{ Gy}$ (niêm mạc, da)</td>
        <td>Có khả năng tái sinh trong liệu trình; không mặc định $K = 0$ cho mọi mô lành</td>
      </tr>
      <tr>
        <td>Mô lành đáp ứng muộn</td>
        <td>$3\\text{ Gy}$ (tủy sống, xương, mô liên kết)</td>
        <td>Nhạy mạnh với liều mỗi phân liều $d$; không so sánh trực tiếp BED khác $\\alpha/\\beta$</td>
      </tr>
    </table>

    <div class="formula-box">
      <h4>Tài liệu tham khảo</h4>
      <ul>
        <li>Slide bài giảng & ghi chép môn Sinh học Bức xạ (Chương Liều hiệu dụng sinh học & Phân liều).</li>
        <li>Hall EJ, Giaccia AJ — <em>Radiobiology for the Radiologist</em> (Chương 3 & Chương 23).</li>
        <li>Joiner MC, van der Kogel AJ — <em>Basic Clinical Radiobiology</em> (Chương 9–12 & Chương 16).</li>
      </ul>
    </div>
    """
    return render_template_string(BASE_HTML, content=content, active_page="ref")


@app.route("/module1", methods=["GET", "POST"])
def module1():
    n, d = 30, 2.0
    ab_tumor, ab_early, ab_late = 10.0, 10.0, 3.0
    d_total_in = 60.0
    res = None
    error_msg = None

    if request.method == "POST":
        try:
            n = int(request.form["n"])
            d = float(request.form["d"])
            ab_tumor = float(request.form["ab_tumor"])
            ab_early = float(request.form["ab_early"])
            ab_late = float(request.form["ab_late"])
            raw_d_total = request.form.get("d_total", "").strip()
            d_total_in = float(raw_d_total) if raw_d_total else n * d
            res = calc_bed_no_repop(n, d, ab_tumor, ab_early, ab_late, d_total_in)
        except (ValueError, KeyError, ZeroDivisionError) as exc:
            error_msg = str(exc)

    detail_html = ""
    if error_msg:
        detail_html = f'<div class="error-box"><strong>Lỗi dữ liệu:</strong> {error_msg}</div>'
    elif res:
        warn_html = ""
        if res["consistency_warning"]:
            warn_html = f'<div class="note"><strong>Lưu ý kiểm tra $D = n \\cdot d$:</strong> {res["consistency_warning"]}</div>'

        # THÊM ĐỒ THỊ VÀO MODULE 1
        detail_html = f"""
        <div class="result-section">
          {warn_html}
          <div class="kpi-grid">
            <div class="kpi">
              <div class="kpi-label">Tổng liều vật lý (D)</div>
              <div class="kpi-value">{res['dose_total']:.2f} Gy</div>
            </div>
            <div class="kpi">
              <div class="kpi-label">BED Mô bướu</div>
              <div class="kpi-value">{res['tumor']['bed']:.2f} Gy</div>
            </div>
            <div class="kpi">
              <div class="kpi-label">BED Mô lành sớm</div>
              <div class="kpi-value">{res['early']['bed']:.2f} Gy</div>
            </div>
            <div class="kpi">
              <div class="kpi-label">BED Mô lành muộn</div>
              <div class="kpi-value">{res['late']['bed']:.2f} Gy</div>
            </div>
          </div>

          <table>
            <tr>
              <th>Đối tượng / Endpoint</th>
              <th>$\\alpha/\\beta$ (Gy)</th>
              <th>$\\text{{BED}} = nd\\left(1 + \\frac{{d}}{{\\alpha/\\beta}}\\right)$</th>
              <th>$\\text{{EQD2}}$ (Gy)</th>
            </tr>
            <tr>
              <td>Mô bướu (Tumor)</td>
              <td>{res['tumor']['alpha_beta']:g}</td>
              <td><strong>{res['tumor']['bed']:.4f} Gy</strong></td>
              <td><strong>{res['tumor']['eqd2']:.4f} Gy</strong></td>
            </tr>
            <tr>
              <td>Mô lành đáp ứng sớm (niêm mạc, da)</td>
              <td>{res['early']['alpha_beta']:g}</td>
              <td><strong>{res['early']['bed']:.4f} Gy</strong></td>
              <td><strong>{res['early']['eqd2']:.4f} Gy</strong></td>
            </tr>
            <tr>
              <td>Mô lành đáp ứng muộn (tủy sống, xương)</td>
              <td>{res['late']['alpha_beta']:g}</td>
              <td><strong>{res['late']['bed']:.4f} Gy</strong></td>
              <td><strong>{res['late']['eqd2']:.4f} Gy</strong></td>
            </tr>
          </table>

          <div class="formula-box">
            <h4>Chi tiết thay số (Calculation)</h4>
            <ul>
              <li><strong>Mô bướu:</strong> <code>{res['tumor']['bed_formula']}</code></li>
              <li><strong>Mô lành đáp ứng sớm:</strong> <code>{res['early']['bed_formula']}</code></li>
              <li><strong>Mô lành đáp ứng muộn:</strong> <code>{res['late']['bed_formula']}</code></li>
            </ul>
          </div>

          <!-- ĐỒ THỊ MODULE 1 -->
          <div style="margin-top: 32px; padding-top: 24px; border-top: 1px dashed var(--border-strong);">
            <h4 style="margin: 0 0 16px; font-size: 16px; color: var(--ink);">Biểu đồ so sánh BED giữa các mô</h4>
            <div style="position: relative; height: 320px; width: 100%;">
              <canvas id="chartM1"></canvas>
            </div>
          </div>
          <script>
            document.addEventListener("DOMContentLoaded", function() {{
              const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
              const textColor = isDark ? '#dfe6f7' : '#18233d';
              const gridColor = isDark ? '#1e2a52' : '#e2e8f4';
              new Chart(document.getElementById('chartM1'), {{
                  type: 'bar',
                  data: {{
                      labels: ['Mô bướu', 'Mô lành sớm', 'Mô lành muộn'],
                      datasets: [{{
                          label: 'BED (Gy)',
                          data: [{res['tumor']['bed']:.4f}, {res['early']['bed']:.4f}, {res['late']['bed']:.4f}],
                          backgroundColor: ['rgba(47, 91, 255, 0.7)', 'rgba(6, 182, 212, 0.7)', 'rgba(124, 92, 255, 0.7)'],
                          borderColor: ['#2f5bff', '#06b6d4', '#7c5cff'],
                          borderWidth: 1.5,
                          borderRadius: 8
                      }}]
                  }},
                  options: {{
                      responsive: true,
                      maintainAspectRatio: false,
                      plugins: {{
                          legend: {{ display: false }},
                          title: {{ display: false }}
                      }},
                      scales: {{
                          y: {{ beginAtZero: true, grid: {{ color: gridColor }}, ticks: {{ color: textColor, font: {{ family: 'Be Vietnam Pro' }} }} }},
                          x: {{ grid: {{ display: false }}, ticks: {{ color: textColor, font: {{ family: 'Be Vietnam Pro', weight: 'bold' }} }} }}
                      }}
                  }}
              }});
            }});
          </script>

          <div class="note">
            <strong>Diễn giải & giới hạn:</strong> Giả định tổn thương dưới mức gây chết được sửa chữa hoàn toàn giữa các phân liều và chưa xét tái sinh tế bào theo thời gian. Không so sánh trực tiếp giá trị BED giữa hai endpoint có $\\alpha/\\beta$ khác nhau.
          </div>
        </div>
        """

    content = f"""
    <div class="card-header">
      <h2>Module 1: BED cho mô lành và mô bướu không tính đến tái sinh</h2>
      <p class="subtitle">Ví dụ lớp: $60\\text{{ Gy}} / 30\\text{{ phân liều}}$ ($d = 2\\text{{ Gy}}$), $\\alpha/\\beta = 10\\text{{ Gy}}$ (bướu, đáp ứng sớm) và $3\\text{{ Gy}}$ (đáp ứng muộn)</p>
    </div>

    <form method="post" action="/module1">
      <div class="grid-2">
        <div class="sub-panel">
          <h4>Thông số phác đồ xạ trị</h4>
          <div class="field"><label>Số phân liều ($n$):</label><input type="number" name="n" value="{n}" required></div>
          <div class="field"><label>Liều mỗi phân liều $d$ (Gy):</label><input type="number" step="any" name="d" value="{d}" required></div>
          <div class="field"><label>Tổng liều đối chiếu $D$ (Gy, tùy chọn):</label><input type="number" step="any" name="d_total" value="{d_total_in}"></div>
        </div>
        <div class="sub-panel">
          <h4>Tỷ số $\\alpha/\\beta$ theo từng nhóm mô</h4>
          <div class="field"><label>$\\alpha/\\beta$ Mô bướu (Gy):</label><input type="number" step="any" name="ab_tumor" value="{ab_tumor}" required></div>
          <div class="field"><label>$\\alpha/\\beta$ Mô lành đáp ứng sớm (Gy):</label><input type="number" step="any" name="ab_early" value="{ab_early}" required></div>
          <div class="field"><label>$\\alpha/\\beta$ Mô lành đáp ứng muộn (Gy):</label><input type="number" step="any" name="ab_late" value="{ab_late}" required></div>
        </div>
      </div>
      <div class="btn-row">
        <button type="submit" class="btn-primary">Tính BED & EQD2</button>
        <a href="/module1" class="btn-secondary">Nạp lại ví dụ lớp (60 Gy/30F)</a>
      </div>
    </form>
    {detail_html}
    """
    return render_template_string(BASE_HTML, content=content, active_page="m1")


@app.route("/module2", methods=["GET", "POST"])
def module2():
    n, d, total_time = 30, 2.0, 39.0
    t_ab, t_tk, t_k, t_dp = 10.0, 28.0, 0.9, 0.0
    e_ab, e_tk, e_k, e_dp = 10.0, 28.0, 0.0, 0.0
    l_ab, l_tk, l_k, l_dp = 3.0, 28.0, 0.0, 0.0

    res = None
    error_msg = None

    if request.method == "POST":
        try:
            n = int(request.form["n"])
            d = float(request.form["d"])
            total_time = float(request.form["total_time"])

            t_ab = float(request.form["t_ab"])
            t_tk = float(request.form["t_tk"])
            t_k = float(request.form["t_k"])
            t_dp = float(request.form["t_dp"])

            e_ab = float(request.form["e_ab"])
            e_tk = float(request.form["e_tk"])
            e_k = float(request.form["e_k"])
            e_dp = float(request.form["e_dp"])

            l_ab = float(request.form["l_ab"])
            l_tk = float(request.form["l_tk"])
            l_k = float(request.form["l_k"])
            l_dp = float(request.form["l_dp"])

            res = calc_bed_repop(
                n=n,
                d=d,
                total_time=total_time,
                tumor_cfg={"ab": t_ab, "tk": t_tk, "k": t_k, "d_prolif": t_dp},
                early_cfg={"ab": e_ab, "tk": e_tk, "k": e_k, "d_prolif": e_dp},
                late_cfg={"ab": l_ab, "tk": l_tk, "k": l_k, "d_prolif": l_dp},
            )
        except (ValueError, KeyError, ZeroDivisionError) as exc:
            error_msg = str(exc)

    detail_html = ""
    if error_msg:
        detail_html = f'<div class="error-box"><strong>Lỗi dữ liệu:</strong> {error_msg}</div>'
    elif res:
        # THÊM ĐỒ THỊ VÀO MODULE 2
        detail_html = f"""
        <div class="result-section">
          <div class="kpi-grid">
            <div class="kpi">
              <div class="kpi-label">Thời gian xạ (T)</div>
              <div class="kpi-value">{res['total_time']:g} ngày</div>
            </div>
            <div class="kpi">
              <div class="kpi-label">BED₀ Mô bướu</div>
              <div class="kpi-value">{res['tumor']['bed_0']:.2f} Gy</div>
            </div>
            <div class="kpi">
              <div class="kpi-label">Hao hụt do tái sinh</div>
              <div class="kpi-value">-{res['tumor']['repop_loss_bed']:.2f} Gy</div>
            </div>
            <div class="kpi">
              <div class="kpi-label">BED Mô bướu (hiệu chỉnh)</div>
              <div class="kpi-value">{res['tumor']['bed_corrected']:.2f} Gy</div>
            </div>
          </div>

          <table>
            <tr>
              <th>Đối tượng</th>
              <th>$\\alpha/\\beta$ (Gy)</th>
              <th>$T_{{\\text{{trì hoãn}}}}$</th>
              <th>$K$ (Gy/ngày)</th>
              <th>$\\text{{BED}}_0$ (Gy)</th>
              <th>$\\text{{BED}} = \\text{{BED}}_0 - K\\max(0, T - T_{{\\text{{trì hoãn}}}})$</th>
            </tr>
            <tr>
              <td>Mô bướu</td>
              <td>{t_ab:g}</td>
              <td>{t_tk:g} ngày</td>
              <td>{t_k:g}</td>
              <td>{res['tumor']['bed_0']:.4f}</td>
              <td><strong>{res['tumor']['bed_corrected']:.4f} Gy</strong></td>
            </tr>
            <tr>
              <td>Mô lành đáp ứng sớm</td>
              <td>{e_ab:g}</td>
              <td>{e_tk:g} ngày</td>
              <td>{e_k:g}</td>
              <td>{res['early']['bed_0']:.4f}</td>
              <td><strong>{res['early']['bed_corrected']:.4f} Gy</strong></td>
            </tr>
            <tr>
              <td>Mô lành đáp ứng muộn</td>
              <td>{l_ab:g}</td>
              <td>{l_tk:g} ngày</td>
              <td>{l_k:g}</td>
              <td>{res['late']['bed_0']:.4f}</td>
              <td><strong>{res['late']['bed_corrected']:.4f} Gy</strong></td>
            </tr>
          </table>

          <div class="formula-box">
            <h4>Chi tiết thay số (Calculation)</h4>
            <ul>
              <li><strong>Mô bướu:</strong> <code>{res['tumor']['bed_corr_formula']}</code></li>
              <li><strong>Mô lành đáp ứng sớm:</strong> <code>{res['early']['bed_corr_formula']}</code></li>
              <li><strong>Mô lành đáp ứng muộn:</strong> <code>{res['late']['bed_corr_formula']}</code></li>
            </ul>
          </div>

          <!-- ĐỒ THỊ MODULE 2 -->
          <div style="margin-top: 32px; padding-top: 24px; border-top: 1px dashed var(--border-strong);">
            <h4 style="margin: 0 0 16px; font-size: 16px; color: var(--ink);">Biểu đồ so sánh BED trước và sau tái sinh</h4>
            <div style="position: relative; height: 320px; width: 100%;">
              <canvas id="chartM2"></canvas>
            </div>
          </div>
          <script>
            document.addEventListener("DOMContentLoaded", function() {{
              const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
              const textColor = isDark ? '#dfe6f7' : '#18233d';
              const gridColor = isDark ? '#1e2a52' : '#e2e8f4';
              new Chart(document.getElementById('chartM2'), {{
                  type: 'bar',
                  data: {{
                      labels: ['Mô bướu', 'Mô lành sớm', 'Mô lành muộn'],
                      datasets: [
                          {{
                              label: 'BED₀ (Trước tái sinh)',
                              data: [{res['tumor']['bed_0']:.4f}, {res['early']['bed_0']:.4f}, {res['late']['bed_0']:.4f}],
                              backgroundColor: 'rgba(148, 163, 184, 0.5)',
                              borderColor: '#94a3b8',
                              borderWidth: 1.5,
                              borderRadius: 6
                          }},
                          {{
                              label: 'BED hiệu chỉnh',
                              data: [{res['tumor']['bed_corrected']:.4f}, {res['early']['bed_corrected']:.4f}, {res['late']['bed_corrected']:.4f}],
                              backgroundColor: 'rgba(47, 91, 255, 0.8)',
                              borderColor: '#2f5bff',
                              borderWidth: 1.5,
                              borderRadius: 6
                          }}
                      ]
                  }},
                  options: {{
                      responsive: true,
                      maintainAspectRatio: false,
                      plugins: {{
                          legend: {{ labels: {{ color: textColor, font: {{ family: 'Be Vietnam Pro' }} }} }}
                      }},
                      scales: {{
                          y: {{ beginAtZero: true, grid: {{ color: gridColor }}, ticks: {{ color: textColor, font: {{ family: 'Be Vietnam Pro' }} }} }},
                          x: {{ grid: {{ display: false }}, ticks: {{ color: textColor, font: {{ family: 'Be Vietnam Pro', weight: 'bold' }} }} }}
                      }}
                  }}
              }});
            }});
          </script>

          <div class="note">
            <strong>Diễn giải & lưu ý học thuật:</strong> Với phác đồ 6 tuần trên lớp ($T = 6 \\times 7 - 2 - 1 = 39\\text{{ ngày}}$), $T_{{\\text{{trì hoãn}}}} = 28\\text{{ ngày}}$, $K = 0{{,}}9\\text{{ Gy/ngày}}$ cho $\\text{{BED}} = 62{{,}}1\\text{{ Gy}}$. Mô lành đáp ứng sớm cũng có thể tái sinh nên cho phép nhập riêng hệ số $K$ thay vì mặc định bằng $0$.
          </div>
        </div>
        """

    content = f"""
    <div class="card-header">
      <h2>Module 2: BED cho mô lành và mô bướu tính đến tái sinh</h2>
      <p class="subtitle">Ví dụ lớp: $60\\text{{ Gy}} / 30\\text{{F}}$ trong 6 tuần ($T = 39\\text{{ ngày}}$), $T_{{\\text{{trì hoãn}}}} = 28\\text{{ ngày}}$, $K = 0{{,}}9\\text{{ Gy/ngày}} \\rightarrow \\text{{BED}} = 62{{,}}1\\text{{ Gy}}$</p>
    </div>

    <form method="post" action="/module2">
      <div class="sub-panel" style="margin-bottom:16px;">
        <h4>Thông số phác đồ & thời gian điều trị chung</h4>
        <div class="grid-3">
          <div class="field"><label>Số phân liều ($n$):</label><input type="number" name="n" value="{n}" required></div>
          <div class="field"><label>Liều mỗi phân liều $d$ (Gy):</label><input type="number" step="any" name="d" value="{d}" required></div>
          <div class="field"><label>Thời gian xạ $T$ (ngày):</label><input type="number" step="any" name="total_time" value="{total_time}" required></div>
        </div>
      </div>

      <div class="grid-3">
        <div class="sub-panel">
          <h4>1. Mô bướu</h4>
          <div class="field"><label>$\\alpha/\\beta$ (Gy):</label><input type="number" step="any" name="t_ab" value="{t_ab}" required></div>
          <div class="field"><label>$T_{{\\text{{trì hoãn}}}}$ (ngày):</label><input type="number" step="any" name="t_tk" value="{t_tk}" required></div>
          <div class="field"><label>$K$ (Gy/ngày):</label><input type="number" step="any" name="t_k" value="{t_k}" required></div>
          <div class="field"><label>$D_{{\\text{{prolif}}}}$ (Gy/ngày, tùy chọn):</label><input type="number" step="any" name="t_dp" value="{t_dp}" required></div>
        </div>

        <div class="sub-panel">
          <h4>2. Mô lành đáp ứng sớm</h4>
          <div class="field"><label>$\\alpha/\\beta$ (Gy):</label><input type="number" step="any" name="e_ab" value="{e_ab}" required></div>
          <div class="field"><label>$T_{{\\text{{trì hoãn}}}}$ (ngày):</label><input type="number" step="any" name="e_tk" value="{e_tk}" required></div>
          <div class="field"><label>$K$ (Gy/ngày):</label><input type="number" step="any" name="e_k" value="{e_k}" required></div>
          <div class="field"><label>$D_{{\\text{{prolif}}}}$ (Gy/ngày, tùy chọn):</label><input type="number" step="any" name="e_dp" value="{e_dp}" required></div>
        </div>

        <div class="sub-panel">
          <h4>3. Mô lành đáp ứng muộn</h4>
          <div class="field"><label>$\\alpha/\\beta$ (Gy):</label><input type="number" step="any" name="l_ab" value="{l_ab}" required></div>
          <div class="field"><label>$T_{{\\text{{trì hoãn}}}}$ (ngày):</label><input type="number" step="any" name="l_tk" value="{l_tk}" required></div>
          <div class="field"><label>$K$ (Gy/ngày):</label><input type="number" step="any" name="l_k" value="{l_k}" required></div>
          <div class="field"><label>$D_{{\\text{{prolif}}}}$ (Gy/ngày, tùy chọn):</label><input type="number" step="any" name="l_dp" value="{l_dp}" required></div>
        </div>
      </div>

      <div class="btn-row">
        <button type="submit" class="btn-primary">Tính BED có tái sinh</button>
        <a href="/module2" class="btn-secondary">Nạp lại ví dụ lớp (60 Gy/30F, T=39)</a>
      </div>
    </form>
    {detail_html}
    """
    return render_template_string(BASE_HTML, content=content, active_page="m2")


@app.route("/module3", methods=["GET", "POST"])
def module3():
    n1, d1, d2, ab = 25, 2.0, 3.0, 4.5
    res = None
    error_msg = None

    if request.method == "POST":
        try:
            n1 = int(request.form["n1"])
            d1 = float(request.form["d1"])
            d2 = float(request.form["d2"])
            ab = float(request.form["ab"])
            res = convert_regimen(n1, d1, d2, ab)
        except (ValueError, KeyError, ZeroDivisionError) as exc:
            error_msg = str(exc)

    detail_html = ""
    if error_msg:
        detail_html = f'<div class="error-box"><strong>Lỗi dữ liệu:</strong> {error_msg}</div>'
    elif res:
        # THÊM ĐỒ THỊ VÀO MODULE 3
        detail_html = f"""
        <div class="result-section">
          <div class="kpi-grid">
            <div class="kpi">
              <div class="kpi-label">BED phác đồ gốc</div>
              <div class="kpi-value">{res['bed1']:.2f} Gy</div>
            </div>
            <div class="kpi">
              <div class="kpi-label">Số phân liều lý thuyết (n₂)</div>
              <div class="kpi-value">{res['n2_exact']:.2f} F</div>
            </div>
            <div class="kpi">
              <div class="kpi-label">Phương án làm tròn xuống</div>
              <div class="kpi-value">{res['n2_floor']} phân liều</div>
            </div>
            <div class="kpi">
              <div class="kpi-label">Phương án làm tròn lên</div>
              <div class="kpi-value">{res['n2_ceil']} phân liều</div>
            </div>
          </div>

          <table>
            <tr>
              <th>Phương án làm tròn số phân liều</th>
              <th>Số phân liều ($n_2$)</th>
              <th>Tổng liều mới ($n_2 \\cdot d_2$)</th>
              <th>$\\text{{BED}}_2$ thực tế (Gy)</th>
              <th>Chênh lệch so với $\\text{{BED}}_1$</th>
            </tr>
            <tr>
              <td>Làm tròn xuống</td>
              <td><strong>{res['n2_floor']} phân liều</strong></td>
              <td>{res['n2_floor'] * res['d2']:.2f} Gy</td>
              <td>{res['bed2_floor']:.4f} Gy</td>
              <td>{res['bed2_floor'] - res['bed1']:+.4f} Gy</td>
            </tr>
            <tr>
              <td>Làm tròn lên</td>
              <td><strong>{res['n2_ceil']} phân liều</strong></td>
              <td>{res['n2_ceil'] * res['d2']:.2f} Gy</td>
              <td>{res['bed2_ceil']:.4f} Gy</td>
              <td>{res['bed2_ceil'] - res['bed1']:+.4f} Gy</td>
            </tr>
          </table>

          <!-- ĐỒ THỊ MODULE 3 -->
          <div style="margin-top: 32px; padding-top: 24px; border-top: 1px dashed var(--border-strong);">
            <h4 style="margin: 0 0 16px; font-size: 16px; color: var(--ink);">Biểu đồ so sánh BED phác đồ gốc và phác đồ chuyển đổi</h4>
            <div style="position: relative; height: 320px; width: 100%;">
              <canvas id="chartM3"></canvas>
            </div>
          </div>
          <script>
            document.addEventListener("DOMContentLoaded", function() {{
              const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
              const textColor = isDark ? '#dfe6f7' : '#18233d';
              const gridColor = isDark ? '#1e2a52' : '#e2e8f4';
              new Chart(document.getElementById('chartM3'), {{
                  type: 'bar',
                  data: {{
                      labels: ['BED phác đồ gốc', 'BED làm tròn xuống', 'BED làm tròn lên'],
                      datasets: [{{
                          label: 'BED (Gy)',
                          data: [{res['bed1']:.4f}, {res['bed2_floor']:.4f}, {res['bed2_ceil']:.4f}],
                          backgroundColor: ['rgba(47, 91, 255, 0.7)', 'rgba(245, 165, 36, 0.7)', 'rgba(16, 185, 129, 0.7)'],
                          borderColor: ['#2f5bff', '#f5a524', '#10b981'],
                          borderWidth: 1.5,
                          borderRadius: 8
                      }}]
                  }},
                  options: {{
                      responsive: true,
                      maintainAspectRatio: false,
                      plugins: {{
                          legend: {{ display: false }}
                      }},
                      scales: {{
                          y: {{ beginAtZero: true, grid: {{ color: gridColor }}, ticks: {{ color: textColor, font: {{ family: 'Be Vietnam Pro' }} }} }},
                          x: {{ grid: {{ display: false }}, ticks: {{ color: textColor, font: {{ family: 'Be Vietnam Pro', weight: 'bold' }} }} }}
                      }}
                  }}
              }});
            }});
          </script>

          <div class="note">
            <strong>Diễn giải học thuật:</strong> Số phân liều $n_2$ phải là số nguyên nên khi làm tròn lên hoặc xuống cần tính lại $\\text{{BED}}_2$ thực tế và đối chiếu thêm độc tính trên mô lành ($\\alpha/\\beta \\approx 3\\text{{ Gy}}$).
          </div>
        </div>
        """

    content = f"""
    <div class="card-header">
      <h2>Module 3: Chuyển đổi phác đồ điều trị</h2>
      <p class="subtitle">Ví dụ lớp: Chuyển $50\\text{{ Gy}} / 25\\text{{F}}$ ($d_1 = 2\\text{{ Gy}}$) sang $d_2 = 3\\text{{ Gy}}$ cho mô bướu vú ($\\alpha/\\beta = 4{{,}}5\\text{{ Gy}}$) $\\rightarrow n_2 \\approx 14{{,}}44$ (làm tròn $14$ phân liều)</p>
    </div>

    <form method="post" action="/module3">
      <div class="grid-2">
        <div class="sub-panel">
          <h4>Phác đồ chuẩn ban đầu (1)</h4>
          <div class="field"><label>Số phân liều $n_1$:</label><input type="number" name="n1" value="{n1}" required></div>
          <div class="field"><label>Liều mỗi phân liều $d_1$ (Gy):</label><input type="number" step="any" name="d1" value="{d1}" required></div>
        </div>
        <div class="sub-panel">
          <h4>Phác đồ mục tiêu (2) & đặc tính mô</h4>
          <div class="field"><label>Liều mỗi phân liều mới $d_2$ (Gy):</label><input type="number" step="any" name="d2" value="{d2}" required></div>
          <div class="field"><label>Tỷ số $\\alpha/\\beta$ của mô duy trì BED (Gy):</label><input type="number" step="any" name="ab" value="{ab}" required></div>
        </div>
      </div>
      <div class="btn-row">
        <button type="submit" class="btn-primary">Chuyển đổi phác đồ</button>
        <a href="/module3" class="btn-secondary">Nạp lại ví dụ lớp (50 Gy/25F → 3 Gy)</a>
      </div>
    </form>
    {detail_html}
    """
    return render_template_string(BASE_HTML, content=content, active_page="m3")


@app.route("/module4", methods=["GET", "POST"])
def module4():
    n_p, d_p, n_e, d_e, ab = 30, 1.8, 5, 2.0, 10.0
    res = None
    error_msg = None

    if request.method == "POST":
        try:
            n_p = int(request.form["n_p"])
            d_p = float(request.form["d_p"])
            n_e = int(request.form["n_e"])
            d_e = float(request.form["d_e"])
            ab = float(request.form["ab"])
            res = repair_schedule(n_p, d_p, n_e, d_e, ab)
        except (ValueError, KeyError, ZeroDivisionError) as exc:
            error_msg = str(exc)

    detail_html = ""
    if error_msg:
        detail_html = f'<div class="error-box"><strong>Lỗi dữ liệu:</strong> {error_msg}</div>'
    elif res:
        # THÊM ĐỒ THỊ VÀO MODULE 4
        detail_html = f"""
        <div class="result-section">
          <div class="kpi-grid">
            <div class="kpi">
              <div class="kpi-label">Tổng liều kế hoạch ($D_p$)</div>
              <div class="kpi-value">{res['d_p_total']:.2f} Gy</div>
            </div>
            <div class="kpi">
              <div class="kpi-label">Tổng liều còn lại ($D_c$)</div>
              <div class="kpi-value">{res['d_c_total']:.2f} Gy</div>
            </div>
            <div class="kpi">
              <div class="kpi-label">Mức phân liều mới ($d_c$)</div>
              <div class="kpi-value">{res['d_c']:.4f} Gy</div>
            </div>
            <div class="kpi">
              <div class="kpi-label">Số phân liều hiệu chỉnh ($n_c$)</div>
              <div class="kpi-value">{res['n_c_round']} F ({res['n_c_exact']:.2f})</div>
            </div>
          </div>

          <table>
            <tr>
              <th>Giai đoạn điều trị</th>
              <th>Số phân liều ($n$)</th>
              <th>Liều / phân liều ($d$)</th>
              <th>Tổng liều ($D$)</th>
            </tr>
            <tr>
              <td>Kế hoạch ban đầu ($p$)</td>
              <td>{res['n_p']}</td>
              <td>{res['d_p']:.4f} Gy</td>
              <td>{res['d_p_total']:.2f} Gy</td>
            </tr>
            <tr>
              <td>Phần đã xạ sai ($e$)</td>
              <td>{res['n_e']}</td>
              <td>{res['d_e']:.4f} Gy</td>
              <td>{res['d_e_total']:.2f} Gy</td>
            </tr>
            <tr>
              <td>Phần hiệu chỉnh còn lại ($c$)</td>
              <td><strong>{res['n_c_round']}</strong> (lý thuyết {res['n_c_exact']:.2f})</td>
              <td><strong>{res['d_c']:.4f} Gy</strong></td>
              <td><strong>{res['d_c_total']:.2f} Gy</strong></td>
            </tr>
          </table>

          <div class="formula-box">
            <h4>Đối chiếu BED kế hoạch và sau hiệu chỉnh</h4>
            <ul>
              <li><strong>Công thức áp dụng:</strong> $D_c = D_p - D_e = {res['d_c_total']:.2f}\\text{{ Gy}}$ ; $d_c = \\frac{{D_p d_p - D_e d_e}}{{D_p - D_e}} = {res['d_c']:.4f}\\text{{ Gy}}$ ; $n_c = \\frac{{D_c}}{{d_c}} = {res['n_c_exact']:.2f}$.</li>
              <li><strong>BED kế hoạch:</strong> {res['bed_plan']:.4f} Gy | <strong>BED sau sửa ({res['n_c_round']} phân liều hiệu chỉnh):</strong> {res['bed_actual_after_repair']:.4f} Gy.</li>
            </ul>
          </div>

          <!-- ĐỒ THỊ MODULE 4 -->
          <div style="margin-top: 32px; padding-top: 24px; border-top: 1px dashed var(--border-strong);">
            <h4 style="margin: 0 0 16px; font-size: 16px; color: var(--ink);">Biểu đồ đối chiếu BED kế hoạch và BED thực tế</h4>
            <div style="position: relative; height: 320px; width: 100%;">
              <canvas id="chartM4"></canvas>
            </div>
          </div>
          <script>
            document.addEventListener("DOMContentLoaded", function() {{
              const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
              const textColor = isDark ? '#dfe6f7' : '#18233d';
              const gridColor = isDark ? '#1e2a52' : '#e2e8f4';
              new Chart(document.getElementById('chartM4'), {{
                  type: 'bar',
                  data: {{
                      labels: ['Kế hoạch ban đầu', 'Sau khi sửa sai'],
                      datasets: [{{
                          label: 'BED (Gy)',
                          data: [{res['bed_plan']:.4f}, {res['bed_actual_after_repair']:.4f}],
                          backgroundColor: ['rgba(47, 91, 255, 0.7)', 'rgba(16, 185, 129, 0.7)'],
                          borderColor: ['#2f5bff', '#10b981'],
                          borderWidth: 1.5,
                          borderRadius: 8
                      }}]
                  }},
                  options: {{
                      responsive: true,
                      maintainAspectRatio: false,
                      plugins: {{
                          legend: {{ display: false }}
                      }},
                      scales: {{
                          y: {{ beginAtZero: true, grid: {{ color: gridColor }}, ticks: {{ color: textColor, font: {{ family: 'Be Vietnam Pro' }} }} }},
                          x: {{ grid: {{ display: false }}, ticks: {{ color: textColor, font: {{ family: 'Be Vietnam Pro', weight: 'bold' }} }} }}
                      }}
                  }}
              }});
            }});
          </script>
        </div>
        """

    content = f"""
    <div class="card-header">
      <h2>Module 4: Sửa sai phân liều</h2>
      <p class="subtitle">Ví dụ lớp: Kế hoạch $30 \\times 1{{,}}8\\text{{ Gy}}$ ($D_p = 54\\text{{ Gy}}$), $5$ phân liều đầu xạ sai $2\\text{{ Gy}}$ ($D_e = 10\\text{{ Gy}}$) $\\rightarrow d_c \\approx 1{{,}}7545\\text{{ Gy}}$, $n_c \\approx 25{{,}}1$ (làm tròn $25$ phân liều, $d_c \\approx 1{{,}}76\\text{{ Gy}}$)</p>
    </div>

    <form method="post" action="/module4">
      <div class="grid-3">
        <div class="sub-panel">
          <h4>Kế hoạch ban đầu (p)</h4>
          <div class="field"><label>Số phân liều $n_p$:</label><input type="number" name="n_p" value="{n_p}" required></div>
          <div class="field"><label>Liều/phân liều $d_p$ (Gy):</label><input type="number" step="any" name="d_p" value="{d_p}" required></div>
        </div>
        <div class="sub-panel">
          <h4>Phần đã xạ sai (e)</h4>
          <div class="field"><label>Số phân liều sai $n_e$:</label><input type="number" name="n_e" value="{n_e}" required></div>
          <div class="field"><label>Liều đã phát sai $d_e$ (Gy):</label><input type="number" step="any" name="d_e" value="{d_e}" required></div>
        </div>
        <div class="sub-panel">
          <h4>Tham số đối chiếu BED</h4>
          <div class="field"><label>Tỷ số $\\alpha/\\beta$ (Gy):</label><input type="number" step="any" name="ab" value="{ab}" required></div>
        </div>
      </div>
      <div class="btn-row">
        <button type="submit" class="btn-primary">Tính hiệu chỉnh phân liều</button>
        <a href="/module4" class="btn-secondary">Nạp lại ví dụ lớp (30×1.8 Gy, sai 5F×2 Gy)</a>
      </div>
    </form>
    {detail_html}
    """
    return render_template_string(BASE_HTML, content=content, active_page="m4")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
