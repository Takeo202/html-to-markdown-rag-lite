#!/usr/bin/env python3
"""Minimal zero-dependency CLI to convert HTML into clean Markdown for RAG."""

import argparse
from html.parser import HTMLParser
import re
import sys


SKIP_TAGS = {"script", "style", "noscript", "svg", "nav", "footer", "aside"}


class SimpleHTMLToMarkdown(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.skip_depth = 0
        self.in_pre = False
        self.in_link_href = ""
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        if tag in SKIP_TAGS:
            self.skip_depth += 1
            return
        if self.skip_depth > 0:
            return

        attr_map = dict(attrs)
        if tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            level = int(tag[1])
            self.parts.append("\n\n" + ("#" * level) + " ")
        elif tag in {"p", "div", "section", "article", "blockquote"}:
            self.parts.append("\n\n")
        elif tag == "br":
            self.parts.append("\n")
        elif tag == "li":
            self.parts.append("\n- ")
        elif tag in {"strong", "b"}:
            self.parts.append("**")
        elif tag in {"em", "i"}:
            self.parts.append("*")
        elif tag == "pre":
            self.in_pre = True
            self.parts.append("\n\n```\n")
        elif tag == "code" and not self.in_pre:
            self.parts.append("`")
        elif tag == "a":
            self.in_link_href = (attr_map.get("href") or "").strip()
            if self.in_link_href:
                self.parts.append("[")

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in SKIP_TAGS:
            if self.skip_depth > 0:
                self.skip_depth -= 1
            return
        if self.skip_depth > 0:
            return

        if tag in {"strong", "b"}:
            self.parts.append("**")
        elif tag in {"em", "i"}:
            self.parts.append("*")
        elif tag == "pre":
            self.in_pre = False
            self.parts.append("\n```\n\n")
        elif tag == "code" and not self.in_pre:
            self.parts.append("`")
        elif tag == "a" and self.in_link_href:
            self.parts.append(f"]({self.in_link_href})")
            self.in_link_href = ""

    def handle_data(self, data: str) -> None:
        if self.skip_depth > 0:
            return
        if self.in_pre:
            self.parts.append(data)
        else:
            cleaned = re.sub(r"\s+", " ", data)
            self.parts.append(cleaned)

    def get_markdown(self) -> str:
        raw = "".join(self.parts)
        lines = [line.strip() for line in raw.splitlines()]
        joined = "\n".join(lines)
        return re.sub(r"\n{3,}", "\n\n", joined).strip()


def convert_html(html_text: str) -> str:
    parser = SimpleHTMLToMarkdown()
    parser.feed(html_text)
    parser.close()
    return parser.get_markdown()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert HTML file or stdin into clean Markdown for RAG."
    )
    parser.add_argument("input_file", nargs="?", help="Path to HTML file (reads stdin if omitted)")
    args = parser.parse_args()

    if args.input_file:
        with open(args.input_file, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
    else:
        content = sys.stdin.read()

    print(convert_html(content))


if __name__ == "__main__":
    main()
