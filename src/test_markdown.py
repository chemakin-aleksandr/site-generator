import unittest

from markdown import (
    BlockType,
    MarkdownParseError,
    block_to_block_type,
    extract_title,
    markdown_to_blocks,
    markdown_to_html_node,
)


class TestMarkDown(unittest.TestCase):
    def test_markdown_to_blocks(self):
        md = """
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
"""
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )

    def test_block_to_block_type(self):
        test_data = [
            ("1. This is a list\n2. with items", BlockType.ORDERED_LIST),
            ("- This is a list\n- with items", BlockType.UNORDERED_LIST),
            ("## This is H2", BlockType.HEADING),
            ("```\nThis is co\nde block```", BlockType.CODE),
            ("> This is co\n> de quote```", BlockType.QUOTE),
            ("This is **bolded** paragraph", BlockType.PARAGRAPH),
        ]

        for block, block_type in test_data:
            self.assertEqual(block_to_block_type(block), block_type, f"for : {block}")

    def test_paragraphs(self):
        md = """
This is **bolded** paragraph
text in a p
tag here

This is another paragraph with _italic_ text and `code` here
        """

        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p><p>This is another paragraph with <i>italic</i> text and <code>code</code> here</p></div>",
        )

    def test_codeblock(self):
        md = """
```
This is text that _should_ remain
the **same** even with inline stuff
```
        """

        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><pre><code>This is text that _should_ remain\nthe **same** even with inline stuff\n</code></pre></div>",
        )

    def test_extract_title(self):
        self.assertEqual(
            "Hello",
            extract_title("# Hello"),
        )
        self.assertEqual(
            "Hello # World",
            extract_title("# Hello # World"),
        )
        with self.assertRaisesRegex(
            MarkdownParseError, "Can't extract title from: #Hello # World"
        ):
            extract_title("#Hello # World")


if __name__ == "__main__":
    unittest.main()
