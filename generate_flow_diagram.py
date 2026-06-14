"""Generates flow_diagram.pdf showing the Kaira RAG system flow, backend module layout,
and frontend tab/data-ingestion flow."""

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from matplotlib.backends.backend_pdf import PdfPages

PAGE_BG = "#0f172a"
GRID_COLOR = "#1e293b"
TEXT_COLOR = "#e2e8f0"
SUBTEXT_COLOR = "#94a3b8"
ARROW_COLOR = "#94a3b8"
LABEL_COLOR = "#cbd5e1"
SHADOW_COLOR = "#020617"

BOX_STYLE = dict(boxstyle="round,pad=0.06,rounding_size=0.1", linewidth=1.6)

NODE_COLORS = {
    "user": "#fbbf24",
    "frontend": "#60a5fa",
    "backend": "#34d399",
    "store": "#a78bfa",
    "external": "#f87171",
    "module": "#38bdf8",
}

NODE_TEXT_COLORS = {
    "user": "#1f2937",
    "frontend": "#0b1220",
    "backend": "#022c1e",
    "store": "#1e1b4b",
    "external": "#3f0d0d",
    "module": "#0c2233",
}

XLIM = (0, 10)
YLIM = (0, 11)


def style_page(ax, title, subtitle=None):
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    ax.axis("off")
    ax.set_facecolor(PAGE_BG)

    for gx in range(1, 10):
        ax.axvline(gx, color=GRID_COLOR, linewidth=0.5, zorder=0)
    for gy in range(1, 11):
        ax.axhline(gy, color=GRID_COLOR, linewidth=0.5, zorder=0)

    ax.text(0.2, 10.7, title, ha="left", va="top", fontsize=18, fontweight="bold", color=TEXT_COLOR)
    if subtitle:
        ax.text(0.2, 10.25, subtitle, ha="left", va="top", fontsize=10, color=SUBTEXT_COLOR)


def draw_box(ax, center, text, kind, width=2.6, height=1.0, fontsize=10):
    x, y = center

    shadow = FancyBboxPatch(
        (x - width / 2 + 0.08, y - height / 2 - 0.08),
        width,
        height,
        facecolor=SHADOW_COLOR,
        edgecolor="none",
        alpha=0.45,
        zorder=2,
        **BOX_STYLE,
    )
    ax.add_patch(shadow)

    box = FancyBboxPatch(
        (x - width / 2, y - height / 2),
        width,
        height,
        facecolor=NODE_COLORS[kind],
        edgecolor="#0f172a",
        alpha=0.95,
        zorder=3,
        **BOX_STYLE,
    )
    ax.add_patch(box)
    ax.text(
        x, y, text, ha="center", va="center", fontsize=fontsize, fontweight="bold",
        color=NODE_TEXT_COLORS[kind], zorder=4, linespacing=1.5,
    )


def draw_arrow(ax, start, end, label="", label_offset=(0, 0.2), connectionstyle=None, color=ARROW_COLOR):
    arrow = FancyArrowPatch(
        start,
        end,
        arrowstyle="-|>",
        mutation_scale=16,
        color=color,
        linewidth=1.6,
        connectionstyle=connectionstyle,
        zorder=1,
    )
    ax.add_patch(arrow)
    if label:
        mx = (start[0] + end[0]) / 2 + label_offset[0]
        my = (start[1] + end[1]) / 2 + label_offset[1]
        ax.text(
            mx, my, label, ha="center", va="center", fontsize=8.5, color=LABEL_COLOR,
            zorder=5, bbox=dict(boxstyle="round,pad=0.18", facecolor=PAGE_BG, edgecolor="none", alpha=0.85),
        )


def draw_note(ax, x, y, text):
    ax.text(
        x, y, text, ha="center", va="center", fontsize=8.5, color=SUBTEXT_COLOR,
        style="italic", zorder=4,
    )


def draw_legend(ax, items, y=0.4, x_start=0.3, spacing=2.35):
    for i, (kind, label) in enumerate(items):
        x = x_start + i * spacing
        ax.add_patch(
            FancyBboxPatch(
                (x, y - 0.12), 0.32, 0.24,
                facecolor=NODE_COLORS[kind], edgecolor="#0f172a", boxstyle="round,pad=0.04", zorder=4,
            )
        )
        ax.text(x + 0.45, y, label, ha="left", va="center", fontsize=8.5, color=SUBTEXT_COLOR, zorder=4)


def footer(fig, text):
    fig.text(0.99, 0.012, text, ha="right", va="bottom", fontsize=8, color=SUBTEXT_COLOR)


def page_system_flow(pdf):
    fig, ax = plt.subplots(figsize=(11, 8.2))
    fig.patch.set_facecolor(PAGE_BG)
    style_page(
        ax,
        "Kaira RAG Chat — System Flow",
        "End-to-end request flow across the React frontend, FastAPI backend, Postgres, ChromaDB, and OpenAI",
    )

    user = (5, 8.75)
    frontend = (5, 7.15)
    backend = (5, 5.35)
    postgres = (1.8, 2.55)
    chroma = (5.0, 2.55)
    openai = (8.2, 2.55)

    draw_box(ax, user, "User\n(browser)", "user", width=2.4, height=0.7)
    draw_box(ax, frontend, "React + Vite Frontend\nChat | Postgres Data | Vector Store | Add Data",
             "frontend", width=6.6, height=0.95)
    draw_box(ax, backend, "FastAPI Backend\n/api/chat   /api/documents   /api/vectors   /api/reload   /api/health",
             "backend", width=7.6, height=1.05)
    draw_box(ax, postgres, "Postgres\nsource_documents", "store", width=2.5, height=1.3)
    draw_box(ax, chroma, "ChromaDB\nvector store", "store", width=2.5, height=1.3)
    draw_box(ax, openai, "OpenAI API\nembeddings + chat", "external", width=2.5, height=1.3)

    # User <-> Frontend
    draw_arrow(ax, (4.3, user[1] - 0.36), (4.3, frontend[1] + 0.48), "ask question /\nadd data",
               label_offset=(-0.05, -0.15))
    draw_arrow(ax, (5.7, frontend[1] + 0.48), (5.7, user[1] - 0.36), "render answer,\nsources, tables",
               label_offset=(0.95, -0.05))

    # Frontend <-> Backend
    draw_arrow(ax, (4.3, frontend[1] - 0.48), (4.3, backend[1] + 0.53), "POST /api/chat\nPOST /api/documents")
    draw_arrow(ax, (5.7, backend[1] + 0.53), (5.7, frontend[1] - 0.48), "JSON response",
               label_offset=(0.85, 0))

    # Backend -> stores / external
    draw_arrow(ax, (3.5, backend[1] - 0.53), (2.4, postgres[1] + 0.66),
               "read / write\nsource_documents", label_offset=(-1.15, 0.05),
               connectionstyle="arc3,rad=0.15")
    draw_arrow(ax, (backend[0], backend[1] - 0.53), (chroma[0], chroma[1] + 0.66),
               "similarity search,\nadd / rebuild vectors", label_offset=(1.5, 0.1))
    draw_arrow(ax, (6.5, backend[1] - 0.53), (7.6, openai[1] + 0.66),
               "embeddings &\nchat completion", label_offset=(1.1, 0.05),
               connectionstyle="arc3,rad=-0.15")

    draw_legend(
        ax,
        [
            ("user", "User"),
            ("frontend", "Frontend"),
            ("backend", "Backend"),
            ("store", "Data store"),
            ("external", "External API"),
        ],
    )

    footer(fig, "Kaira Technologies RAG  ·  page 1 of 3")

    pdf.savefig(fig, facecolor=PAGE_BG)
    plt.close(fig)


def page_backend_modules(pdf):
    fig, ax = plt.subplots(figsize=(11, 8.2))
    fig.patch.set_facecolor(PAGE_BG)
    style_page(
        ax,
        "Backend Module Layout",
        "backend/app/ — request handling, configuration, data access, embeddings, and ingestion",
    )

    main = (5, 8.6)
    config = (5, 6.95)
    db = (2.7, 4.55)
    vector_store = (7.3, 4.55)
    embeddings = (2.7, 1.95)
    scraper = (7.3, 1.95)

    draw_box(ax, main, "main.py\nFastAPI app, routes & request/response models", "backend", width=6.4, height=0.85)
    draw_box(ax, config, "config.py\nSettings loaded from .env (pydantic-settings)", "module", width=5.4, height=0.85)
    draw_box(ax, db, "db.py\nfetch_documents()\nfetch_documents_page()\ncount_documents()\ninsert_document()",
             "store", width=4.2, height=1.7, fontsize=9.5)
    draw_box(ax, vector_store, "vector_store.py\nrebuild_collection()\nadd_document()\nsearch()\nget_vector_records()",
             "store", width=4.2, height=1.7, fontsize=9.5)
    draw_box(ax, embeddings, "embeddings.py\ncreate_embeddings()\n(OpenAI client)", "external", width=4.0, height=1.4, fontsize=9.5)
    draw_box(ax, scraper, "scraper.py\nfetch_text_from_url()\n(requests + BeautifulSoup)", "module", width=4.0, height=1.4, fontsize=9.5)

    # main -> config
    draw_arrow(ax, (main[0], main[1] - 0.425), (config[0], config[1] + 0.425), "settings")

    # main -> db and main -> vector_store
    draw_arrow(ax, (main[0] - 1.6, main[1] - 0.425), (db[0] + 0.5, db[1] + 0.85),
               "fetch / insert\ndocuments", label_offset=(-1.4, 0.3), connectionstyle="arc3,rad=0.2")
    draw_arrow(ax, (main[0] + 1.6, main[1] - 0.425), (vector_store[0] - 0.5, vector_store[1] + 0.85),
               "search / add /\nrebuild vectors", label_offset=(1.5, 0.3), connectionstyle="arc3,rad=-0.2")

    # db, vector_store -> config (settings)
    draw_arrow(ax, (db[0], db[1] + 0.85), (config[0] - 1.8, config[1] - 0.425),
               connectionstyle="arc3,rad=-0.15")
    draw_arrow(ax, (vector_store[0], vector_store[1] + 0.85), (config[0] + 1.8, config[1] - 0.425),
               connectionstyle="arc3,rad=0.15")

    # vector_store -> embeddings
    draw_arrow(ax, (vector_store[0] - 1.4, vector_store[1] - 0.85), (embeddings[0] + 1.4, embeddings[1] + 0.7),
               "create_embeddings()", label_offset=(0.3, 0.45), connectionstyle="arc3,rad=0.15")

    # scraper -> vector_store
    draw_arrow(ax, (scraper[0], scraper[1] + 0.7), (vector_store[0], vector_store[1] - 0.85),
               "scraped text\n(Add Data tab)")

    draw_note(ax, embeddings[0], embeddings[1] - 0.85, "also reads settings from config.py")
    draw_note(ax, scraper[0], scraper[1] - 0.85, "invoked by main.py to fetch + clean URL content")

    draw_legend(
        ax,
        [
            ("backend", "Entry point"),
            ("module", "Config / utils"),
            ("store", "Data access"),
            ("external", "External API"),
        ],
    )

    footer(fig, "Kaira Technologies RAG  ·  page 2 of 3")

    pdf.savefig(fig, facecolor=PAGE_BG)
    plt.close(fig)


def page_frontend_and_ingestion(pdf):
    fig, ax = plt.subplots(figsize=(11, 8.2))
    fig.patch.set_facecolor(PAGE_BG)
    style_page(
        ax,
        "Frontend Tabs & Data Ingestion Flow",
        "How the four UI tabs map to backend endpoints, and how new data becomes searchable",
    )

    app = (5, 8.7)
    chat_tab = (1.35, 6.9)
    docs_tab = (3.8, 6.9)
    vectors_tab = (6.25, 6.9)
    add_tab = (8.7, 6.9)

    draw_box(ax, app, "App.tsx — tab navigation", "frontend", width=4.8, height=0.8, fontsize=11)

    draw_box(ax, chat_tab, "Chat tab\nPOST /api/chat\n(answer + sources)", "frontend", width=2.1, height=1.3, fontsize=9)
    draw_box(ax, docs_tab, "Postgres Data tab\nGET /api/documents\n(paged rows)", "frontend", width=2.1, height=1.3, fontsize=9)
    draw_box(ax, vectors_tab, "Vector Store tab\nGET /api/vectors\n(paged embeddings)", "frontend", width=2.1, height=1.3, fontsize=9)
    draw_box(ax, add_tab, "Add Data tab\nPOST /api/documents\n(text or URL)", "frontend", width=2.1, height=1.3, fontsize=9)

    for tab in (chat_tab, docs_tab, vectors_tab, add_tab):
        draw_arrow(ax, (tab[0], app[1] - 0.41), (tab[0], tab[1] + 0.66))

    # Ingestion pipeline (driven by Add Data tab)
    paste = (3.2, 5.0)
    url = (6.8, 5.0)
    scrape = (2.0, 3.0)
    insert = (5.0, 3.0)
    embed = (8.0, 3.0)
    searchable = (5, 1.3)

    draw_box(ax, paste, "Paste text", "user", width=3.0, height=1.0, fontsize=10)
    draw_box(ax, url, "Provide a URL", "user", width=3.0, height=1.0, fontsize=10)
    draw_box(ax, scrape, "scraper.py\nextract page text", "module", width=2.6, height=1.0, fontsize=9)
    draw_box(ax, insert, "db.py\ninsert_document()\n(Postgres)", "store", width=2.6, height=1.0, fontsize=9)
    draw_box(ax, embed, "vector_store.py\nadd_document()\n(embed + ChromaDB)", "store", width=2.6, height=1.0, fontsize=9)
    draw_box(ax, searchable, "Available immediately to Chat tab searches", "backend", width=4.2, height=0.9, fontsize=9.5)

    draw_arrow(ax, (add_tab[0] - 1.2, add_tab[1] - 0.66), (paste[0] + 1.2, paste[1] + 0.5),
               connectionstyle="arc3,rad=0.2")
    draw_arrow(ax, (add_tab[0] - 0.4, add_tab[1] - 0.66), (url[0] + 1.0, url[1] + 0.5),
               connectionstyle="arc3,rad=0.1")

    draw_arrow(ax, (url[0] - 1.0, url[1] - 0.5), (scrape[0] + 0.6, scrape[1] + 0.5), "fetch HTML",
               label_offset=(0.35, 0.45), connectionstyle="arc3,rad=0.15")
    draw_arrow(ax, (paste[0] - 0.2, paste[1] - 0.5), (insert[0] - 0.6, insert[1] + 0.5), "raw text",
               label_offset=(-0.9, -0.15), connectionstyle="arc3,rad=-0.15")
    draw_arrow(ax, (scrape[0] + 1.31, scrape[1]), (insert[0] - 1.31, insert[1]), "clean text")
    draw_arrow(ax, (insert[0] + 1.31, insert[1]), (embed[0] - 1.31, embed[1]), "stored row")
    draw_arrow(ax, (embed[0] - 0.7, embed[1] - 0.51), (searchable[0] + 0.9, searchable[1] + 0.46),
               connectionstyle="arc3,rad=0.2")

    draw_legend(
        ax,
        [
            ("frontend", "UI tab"),
            ("user", "User input"),
            ("module", "Processing"),
            ("store", "Data store"),
            ("backend", "Outcome"),
        ],
    )

    footer(fig, "Kaira Technologies RAG  ·  page 3 of 3")

    pdf.savefig(fig, facecolor=PAGE_BG)
    plt.close(fig)


if __name__ == "__main__":
    output_path = "flow_diagram.pdf"
    with PdfPages(output_path) as pdf:
        page_system_flow(pdf)
        page_backend_modules(pdf)
        page_frontend_and_ingestion(pdf)
    print(f"Wrote {output_path}")
