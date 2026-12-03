#!/usr/bin/env python3
"""Export trilingual .srt tracks from video/subs.json and render EN/ZH/FR essays to A4 PDF + QA PNGs."""

from __future__ import annotations

import functools
import http.server
import json
import re
import shutil
import socketserver
import threading
from pathlib import Path

import pymupdf
from playwright.sync_api import sync_playwright

EXPO_ROOT = Path(__file__).resolve().parent.parent
SUBS_JSON = EXPO_ROOT / "video" / "subs.json"
OUT_DIR = EXPO_ROOT / "build" / "out"
PDF_QA_ROOT = OUT_DIR / "pdf_qa"

PDF_SPECS: list[tuple[str, str, str, str]] = [
    (
        "en",
        "essay.html",
        "poincare_exposition.pdf",
        'JSP-000007 Exposition · The Three-Dimensional Poincaré Conjecture &amp; Lean 4 Formalization · Page <span class="pageNumber"></span> / <span class="totalPages"></span>',
    ),
    (
        "zh",
        "essay.zh.html",
        "poincare_exposition_zh.pdf",
        'JSP-000007 专题解析 · 三维庞加莱猜想与 Lean 4 形式化证明 · 第 <span class="pageNumber"></span> / <span class="totalPages"></span> 页',
    ),
    (
        "fr",
        "essay.fr.html",
        "poincare_exposition_fr.pdf",
        'Exposé JSP-000007 · La conjecture de Poincaré en dimension 3 &amp; Lean 4 · Page <span class="pageNumber"></span> / <span class="totalPages"></span>',
    ),
]


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return


class ReusableTCPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True


def format_srt_ts(sec: float) -> str:
    ms_total = max(0, int(round(sec * 1000.0)))
    hh = ms_total // 3_600_000
    rem = ms_total % 3_600_000
    mm = rem // 60_000
    rem %= 60_000
    ss = rem // 1000
    ms = rem % 1000
    return f"{hh:02d}:{mm:02d}:{ss:02d},{ms:03d}"


def export_srts() -> list[Path]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    subs = json.loads(SUBS_JSON.read_text(encoding="utf-8"))

    tracks = {
        "en": OUT_DIR / "subtitles_en.srt",
        "zh": OUT_DIR / "subtitles_zh.srt",
        "fr": OUT_DIR / "subtitles_fr.srt",
        "bilingual_en_zh": OUT_DIR / "subtitles_bilingual_en_zh.srt",
    }
    written: list[Path] = []
    for mode, path in tracks.items():
        blocks: list[str] = []
        for idx, item in enumerate(subs, start=1):
            ts = f"{format_srt_ts(float(item['t0']))} --> {format_srt_ts(float(item['t1']))}"
            if mode == "bilingual_en_zh":
                body = f"{item['en'].strip()}\n{item['zh'].strip()}"
            else:
                body = item[mode].strip()
            blocks.append(f"{idx}\n{ts}\n{body}")
        path.write_text("\n\n".join(blocks) + "\n", encoding="utf-8")
        written.append(path)
        print(f"Exported {path} ({len(subs)} cues)")
    return written


def render_pdf_qa_pages(lang_code: str, pdf_path: Path) -> list[Path]:
    qa_dir = PDF_QA_ROOT / lang_code
    if qa_dir.exists():
        shutil.rmtree(qa_dir)
    qa_dir.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open(str(pdf_path))
    pages: list[Path] = []
    mat = pymupdf.Matrix(2.0, 2.0)
    for idx, pg in enumerate(doc, start=1):
        pix = pg.get_pixmap(matrix=mat, alpha=False)
        out = qa_dir / f"page_{idx:02d}.png"
        pix.save(str(out))
        pages.append(out)
    print(f"Rendered {len(pages)} PDF QA PNGs in {qa_dir}")
    return pages


def export_all_pdfs() -> list[Path]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    handler = functools.partial(QuietHandler, directory=str(EXPO_ROOT))
    pdfs: list[Path] = []
    with ReusableTCPServer(("127.0.0.1", 0), handler) as httpd:
        port = httpd.server_address[1]
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page(viewport={"width": 1280, "height": 900})
                for lang_code, html_name, pdf_name, footer_text in PDF_SPECS:
                    url = f"http://127.0.0.1:{port}/{html_name}"
                    pdf_out = OUT_DIR / pdf_name
                    page.goto(url, wait_until="networkidle", timeout=60_000)

                    page.evaluate(
                        """async () => {
                            if (document.fonts && document.fonts.ready) {
                                await document.fonts.ready;
                            }
                            if (window.MathJax && window.MathJax.startup && window.MathJax.startup.promise) {
                                await window.MathJax.startup.promise;
                            }
                            const imgs = Array.from(document.images);
                            await Promise.all(imgs.map(img => img.complete ? Promise.resolve() : new Promise((res, rej) => {
                                img.onload = res;
                                img.onerror = () => rej(new Error('Image failed: ' + img.src));
                            })));
                        }"""
                    )

                    checks = page.evaluate(
                        """() => {
                            const imgs = Array.from(document.images).map(i => ({src: i.getAttribute('src'), ok: i.complete && i.naturalWidth > 0, w: i.naturalWidth}));
                            const mjxCount = document.querySelectorAll('mjx-container').length;
                            const mathErrors = document.querySelectorAll('mjx-merror').length;
                            const clone = document.body.cloneNode(true);
                            clone.querySelectorAll('script, style, pre, code, mjx-container').forEach(el => el.remove());
                            const visibleText = clone.innerText || '';
                            return { imgs, mjxCount, mathErrors, visibleText };
                        }"""
                    )

                    bad_imgs = [im for im in checks["imgs"] if not im["ok"]]
                    if bad_imgs:
                        raise RuntimeError(f"Broken images in {html_name}: {bad_imgs}")
                    if checks["mjxCount"] < 20:
                        raise RuntimeError(f"Expected MathJax rendering in {html_name}, got only {checks['mjxCount']} nodes")
                    if checks["mathErrors"] > 0:
                        raise RuntimeError(f"MathJax reported {checks['mathErrors']} errors in {html_name}")

                    stray_tex = re.findall(r"\$\$|\\\[|\\\(|\\[a-zA-Z]{3,}", checks["visibleText"])
                    if stray_tex:
                        raise RuntimeError(f"Found unrendered TeX markers in {html_name}: {stray_tex[:5]}")

                    footer_html = (
                        '<div style="width:100%;font-size:8px;color:#555555;'
                        'font-family:system-ui,-apple-system,sans-serif;text-align:center;padding:0 15mm;">'
                        f'{footer_text}</div>'
                    )

                    page.pdf(
                        path=str(pdf_out),
                        format="A4",
                        print_background=True,
                        display_header_footer=True,
                        header_template="<div></div>",
                        footer_template=footer_html,
                        margin={"top": "16mm", "right": "15mm", "bottom": "18mm", "left": "15mm"},
                    )
                    print(
                        f"Exported {pdf_out} (MathJax containers={checks['mjxCount']}, "
                        f"images={len(checks['imgs'])} OK, 0 MathJax errors)"
                    )
                    render_pdf_qa_pages(lang_code, pdf_out)
                    pdfs.append(pdf_out)
                browser.close()
        finally:
            httpd.shutdown()
    return pdfs


def main() -> None:
    export_srts()
    export_all_pdfs()


if __name__ == "__main__":
    main()
