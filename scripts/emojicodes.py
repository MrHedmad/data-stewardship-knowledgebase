#!/usr/bin/env python3
"""mdBook preprocessor that replaces :emoji_codes: with emoji characters.

It replaces the mdbook-emojicodes plugin, which does not support mdBook 0.5.
Only the codes listed in EMOJI are replaced; any other :text: is left alone,
and nothing inside code blocks or inline code is touched.

To add a new tag, add its code here and describe it in src/emoji_key.md.
"""
import json
import re
import sys

EMOJI = {
    # Type of content
    "curly_loop": "➰",
    "speech_balloon": "\U0001f4ac",
    "newspaper": "\U0001f4f0",
    "office": "\U0001f3e2",
    "judge": "\U0001f9d1‍⚖️",
    "bookmark_tabs": "\U0001f4d1",
    "page_facing_up": "\U0001f4c4",
    "page_with_curl": "\U0001f4c3",
    "closed_book": "\U0001f4d5",
    "information_desk_person": "\U0001f481",
    "memo": "\U0001f4dd",
    "hammer": "\U0001f528",
    # Format of content
    "small_red_triangle_down": "\U0001f53b",
    "small_orange_diamond": "\U0001f538",
    "arrow_forward": "▶️",
    # Language
    "it": "\U0001f1ee\U0001f1f9",
    "fr": "\U0001f1eb\U0001f1f7",
    "es": "\U0001f1ea\U0001f1f8",
    "de": "\U0001f1e9\U0001f1ea",
    "nl": "\U0001f1f3\U0001f1f1",
    # Accessibility
    "lock": "\U0001f512",
    "closed_lock_with_key": "\U0001f510",
    # Content quality
    "beginner": "\U0001f530",
    "star": "⭐",
    "x": "❌",
    # Other
    "cookie": "\U0001f36a",
    "inbox_tray": "\U0001f4e5",
    "black_circle": "⚫",
}

CODE = re.compile(r":([a-z0-9_+\-]+):")
# Fenced code blocks and inline code spans are kept as they are.
SKIP = re.compile(r"(^[ \t]*(```|~~~)[\s\S]*?^[ \t]*\2[^\n]*$|`[^`\n]+`)", re.M)


def replace_codes(text):
    def swap(match):
        return EMOJI.get(match.group(1), match.group(0))

    out, last = [], 0
    for m in SKIP.finditer(text):
        out.append(CODE.sub(swap, text[last:m.start()]))
        out.append(m.group(0))
        last = m.end()
    out.append(CODE.sub(swap, text[last:]))
    return "".join(out)


def walk(items):
    for item in items:
        chapter = item.get("Chapter") if isinstance(item, dict) else None
        if chapter:
            chapter["content"] = replace_codes(chapter["content"])
            walk(chapter.get("sub_items", []))


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "supports":
        sys.exit(0)  # works with every renderer
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    _context, book = json.load(sys.stdin)
    # mdBook 0.5 calls the list "items"; 0.4 called it "sections".
    walk(book.get("items", book.get("sections", [])))
    json.dump(book, sys.stdout, ensure_ascii=False)


if __name__ == "__main__":
    main()
