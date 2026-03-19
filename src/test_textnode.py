import unittest

from textnode import (
    TextNode,
    TextNodeParseError,
    TextType,
    extract_markdown_images,
    extract_markdown_links,
    split_nodes_delimiter,
    split_nodes_image,
    split_nodes_link,
    text_node_to_html_node,
    text_to_textnodes,
)


class TestTextNode(unittest.TestCase):
    def test_eq(self):
        node1 = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.BOLD)
        self.assertEqual(node1, node2)

    def test_not_eq_text(self):
        node1 = TextNode("This is a text node!", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.BOLD)
        self.assertNotEqual(node1, node2)

    def test_not_eq_type(self):
        node1 = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.ITALIC)
        self.assertNotEqual(node1, node2)

    def test_not_eq_url(self):
        node1 = TextNode("This is a text node", TextType.BOLD, "http://www.google.com")
        node2 = TextNode("This is a text node", TextType.BOLD, "https://www.google.com")
        self.assertNotEqual(node1, node2)

    def test_link_to_html_node(self):
        node1 = TextNode("Link to google", TextType.LINK, "http://www.google.com")
        html_node = text_node_to_html_node(node1)
        self.assertIsNotNone(html_node)
        self.assertEqual(
            html_node.to_html(), '<a href="http://www.google.com">Link to google</a>'
        )

    def test_text(self):
        node = TextNode("This is a text node", TextType.TEXT)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, None)
        self.assertEqual(html_node.value, "This is a text node")

    def test_worg_type(self):
        node = TextNode("This is a text node", "NO TYPE")
        with self.assertRaisesRegex(ValueError, "Invalid node type: NO TYPE"):
            html_node = text_node_to_html_node(node)

    def test_split_nodes_delimiter_bold(self):
        node = TextNode("This is text with a **code block** word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(
            new_nodes,
            [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("code block", TextType.BOLD),
                TextNode(" word", TextType.TEXT),
            ],
        )

    def test_split_nodes_wrong_syntax(self):
        node = TextNode("This is text **with a **code block word** word", TextType.TEXT)
        with self.assertRaisesRegex(TextNodeParseError, "Invalid Markdown syntax."):
            new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)

    def test_split_nodes_delimiter_bold_and_code(self):
        node = TextNode("This is text **with** a `code block` word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(
            new_nodes,
            [
                TextNode("This is text ", TextType.TEXT),
                TextNode("with", TextType.BOLD),
                TextNode(" a `code block` word", TextType.TEXT),
            ],
        )

    def test_split_nodes_delimiter_bold_2_word(self):
        node = TextNode("This is text **with** a **code block** word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(
            new_nodes,
            [
                TextNode("This is text ", TextType.TEXT),
                TextNode("with", TextType.BOLD),
                TextNode(" a ", TextType.TEXT),
                TextNode("code block", TextType.BOLD),
                TextNode(" word", TextType.TEXT),
            ],
        )

    def test_split_nodes_delimiter_not_present(self):
        node = TextNode("This is text with a code block word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(
            new_nodes,
            [TextNode("This is text with a code block word", TextType.TEXT)],
        )

    def test_extract_markdown_images(self):
        text = "This is text with a ![rick roll](https://i.imgur.com/aKaOqIh.gif) and ![obi wan](https://i.imgur.com/fJRm4Vk.jpeg)"
        images = extract_markdown_images(text)
        self.assertListEqual(
            images,
            [
                ("rick roll", "https://i.imgur.com/aKaOqIh.gif"),
                ("obi wan", "https://i.imgur.com/fJRm4Vk.jpeg"),
            ],
        )

    def test_extract_markdown_links(self):
        text = "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)"
        links = extract_markdown_links(text)
        self.assertListEqual(
            links,
            [
                ("to boot dev", "https://www.boot.dev"),
                ("to youtube", "https://www.youtube.com/@bootdotdev"),
            ],
        )

    def test_extract_links_and_mages(self):
        text = "This is text with a link ![rick roll](https://i.imgur.com/aKaOqIh.gif) and [to youtube](https://www.youtube.com/@bootdotdev)"

        links = extract_markdown_links(text)
        self.assertListEqual(
            links,
            [
                ("to youtube", "https://www.youtube.com/@bootdotdev"),
            ],
        )
        images = extract_markdown_images(text)
        self.assertListEqual(
            images,
            [
                ("rick roll", "https://i.imgur.com/aKaOqIh.gif"),
            ],
        )

    def test_split_images(self):
        node = TextNode(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.TEXT),
                TextNode(
                    "second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"
                ),
            ],
            new_nodes,
        )

    def test_split_links(self):
        node = TextNode(
            "This is text with an [link1](https://link1.com) and another [link2](https://link2.com)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("link1", TextType.LINK, "https://link1.com"),
                TextNode(" and another ", TextType.TEXT),
                TextNode("link2", TextType.LINK, "https://link2.com"),
            ],
            new_nodes,
        )
        node = TextNode(
            "[Why Glorfindel is More Impressive than Legolas](/blog/glorfindel)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode(
                    "Why Glorfindel is More Impressive than Legolas",
                    TextType.LINK,
                    "/blog/glorfindel",
                )
            ],
            new_nodes,
        )

    def test_split_links_from_nodes(self):
        nodes = [
            TextNode(
                "This is ",
                TextType.TEXT,
            ),
            TextNode(
                "text",
                TextType.BOLD,
            ),
            TextNode(
                " with an [link1](https://link1.com) ",
                TextType.TEXT,
            ),
            TextNode(
                "and",
                TextType.BOLD,
            ),
            TextNode(
                " another [link2](https://link2.com). End.",
                TextType.TEXT,
            ),
        ]
        new_nodes = split_nodes_link(nodes)
        self.assertListEqual(
            [
                TextNode(
                    "This is ",
                    TextType.TEXT,
                ),
                TextNode(
                    "text",
                    TextType.BOLD,
                ),
                TextNode(
                    " with an ",
                    TextType.TEXT,
                ),
                TextNode("link1", TextType.LINK, "https://link1.com"),
                TextNode(
                    " ",
                    TextType.TEXT,
                ),
                TextNode(
                    "and",
                    TextType.BOLD,
                ),
                TextNode(
                    " another ",
                    TextType.TEXT,
                ),
                TextNode("link2", TextType.LINK, "https://link2.com"),
                TextNode(
                    ". End.",
                    TextType.TEXT,
                ),
            ],
            new_nodes,
        )

    def test_split_nothing(self):
        node = TextNode(
            "This is just a plain text",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode("This is just a plain text", TextType.TEXT),
            ],
            new_nodes,
        )

    def test_text_to_textnodes(self):
        text = "This is **text** with an _italic_ word and a `code block` and an ![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) and a [link](https://boot.dev)"
        nodes = text_to_textnodes(text)
        self.assertEqual(
            nodes,
            [
                TextNode("This is ", TextType.TEXT),
                TextNode("text", TextType.BOLD),
                TextNode(" with an ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word and a ", TextType.TEXT),
                TextNode("code block", TextType.CODE),
                TextNode(" and an ", TextType.TEXT),
                TextNode(
                    "obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"
                ),
                TextNode(" and a ", TextType.TEXT),
                TextNode("link", TextType.LINK, "https://boot.dev"),
            ],
        )


if __name__ == "__main__":
    unittest.main()
