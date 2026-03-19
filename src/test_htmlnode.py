import unittest

from htmlhode import HTMLNode, LeafNode, ParentNode


class TestHTMLNode(unittest.TestCase):
    def test_create(self):
        node = HTMLNode("p", "Hello from p", [], props={})
        self.assertTrue(
            node.tag == "p"
            and node.value == "Hello from p"
            and node.children == []
            and node.props == {}
        )

    def test_create_default(self):
        node = HTMLNode()
        self.assertEqual(repr(node), "HTMLNode(None, None, None, None)")

    def test_props_to_html(self):
        node = HTMLNode(
            "a", "link to", props={"href": "http://www.google.com", "target": "_blank"}
        )
        self.assertEqual(
            node.props_to_html(), 'href="http://www.google.com" target="_blank"'
        )


class TestLeafNode(unittest.TestCase):
    def test_create(self):
        node = LeafNode("p", "This is paragaph of text.")
        self.assertTrue(node.tag == "p" and node.value == "This is paragaph of text.")

    def test_to_html(self):
        node = LeafNode("p", "This is paragaph of text.")
        self.assertEqual(node.to_html(), "<p>This is paragaph of text.</p>")

    def test_plain_to_html(self):
        node = LeafNode(None, "This is plain of text.")
        self.assertEqual(node.to_html(), "This is plain of text.")

    def test_to_html_with_props(self):
        node = LeafNode(
            "a",
            "Link to google.",
            props={"href": "http://www.google.com", "target": "_blank"},
        )
        self.assertEqual(
            node.to_html(),
            '<a href="http://www.google.com" target="_blank">Link to google.</a>',
        )

    def test_repr(self):
        node = LeafNode("p", "This is paragaph of text.")
        self.assertEqual(repr(node), 'LeafNode("p", "This is paragaph of text.", None)')


class TestParentNode(unittest.TestCase):
    def test_no_tag(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode(None, [child_node])

        with self.assertRaisesRegex(ValueError, "Tag is not set or empty") as e:
            parent_node.to_html()

    def test_to_html_without_children(self):
        parent_node = ParentNode("div", [])

        with self.assertRaisesRegex(ValueError, "Children are not set or empty") as e:
            parent_node.to_html()

    def test_to_html_with_children(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")

    def test_to_html_with_grandchildren(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            "<div><span><b>grandchild</b></span></div>",
        )


if __name__ == "__main__":
    unittest.main()
