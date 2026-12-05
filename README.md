# html-to-markdown-rag-lite

Minimal, zero-dependency Python CLI utility using the standard library (`html.parser`) to strip `<script>`, `<style>`, `<nav>`, and `<footer>` noise and extract clean Markdown-ready text for Retrieval-Augmented Generation (RAG) ingestion.

> **Need live URL fetching, readability filtering & one-click Markdown export?**  
> Try the zero-install browser interface on **[AIANDIA HTML to Markdown Extractor for RAG](https://www.aiandia.com/en/applications/extracteur-html-vers-markdown-rag/)**.

## Quick Start

```bash
python html_to_md.py page.html > clean.md
