import re
from enum import Enum
from functools import partial
from typing import Callable, Tuple, override

from htmlhode import HTMLNode, LeafNode


class TextType(Enum):
    TEXT = "text"
    BOLD = "bold"
    ITALIC = "italic"
    CODE = "code"
    LINK = "link"
    IMAGE = "image"


class TextNodeParseError(Exception):
    pass


class TextNode:
    def __init__(self, text: str, text_type: TextType, url: str | None = None):
        self.text: str = text
        self.text_type: TextType = text_type
        self.url: str | None = url

    @override
    def __eq__(self, other: object, /) -> bool:
        return (
            isinstance(other, TextNode)
            and other.text == self.text
            and other.text_type == self.text_type
            and other.url == self.url
        )

    @override
    def __repr__(self) -> str:
        return f"TextNode({self.text}, {self.text_type.value}, {self.url})"


def text_node_to_html_node(text_node: TextNode) -> HTMLNode | None:
    html_node = None

    if text_node.text_type == TextType.TEXT:
        html_node = LeafNode(None, text_node.text)
    elif text_node.text_type == TextType.BOLD:
        html_node = LeafNode("b", text_node.text)
    elif text_node.text_type == TextType.ITALIC:
        html_node = LeafNode("i", text_node.text)
    elif text_node.text_type == TextType.CODE:
        html_node = LeafNode("code", text_node.text)
    elif text_node.text_type == TextType.LINK:
        html_node = LeafNode("a", text_node.text, props={"href": text_node.url})
    elif text_node.text_type == TextType.IMAGE:
        html_node = LeafNode(
            "image",
            value="",
            props={"src": text_node.url, "alt": text_node.text},
        )
    else:
        raise ValueError(f"Invalid node type: {text_node.text_type}")

    return html_node


def split_nodes_delimiter(nodes: list[TextNode], delimiter, text_type: TextType):
    new_nodes = []
    for node in nodes:
        parts = node.text.split(delimiter)
        if not parts:
            new_nodes.append(node)
            continue

        if len(parts) % 2 == 0:
            raise TextNodeParseError(
                f"Invalid Markdown syntax in: {node.text}. Can't extract: {delimiter}"
            )

        for i, part in enumerate(parts):
            if i % 2 == 0:
                new_nodes.append(TextNode(part, node.text_type))
            else:
                new_nodes.append(TextNode(part, text_type))

    return new_nodes


def extract_and_split(
    node: TextNode,
    extractor: Callable,
    delimiter: str,
    text_type: TextType,
):
    new_nodes = []
    extract = extractor(node.text)
    if not extract:
        return [node]

    current_node = node
    for e in extract:
        splitter = delimiter.format(*e)
        parts = current_node.text.split(splitter, 1)
        if len(parts) == 1:
            new_nodes.append(node)
            continue

        if parts[0]:
            new_nodes.append(TextNode(parts[0], node.text_type))

        text, url = e
        new_nodes.append(TextNode(text, text_type, url))

        current_node = TextNode(parts[1], node.text_type)

    if current_node != new_nodes[-1] and current_node.text:
        new_nodes.append(current_node)

    return new_nodes


def split_nodes_image(nodes: list[TextNode]):
    extractor = extract_markdown_images
    delimiter = "![{0}]({1})"
    text_type = TextType.IMAGE
    new_nodes = []
    for node in nodes:
        new_nodes.extend(extract_and_split(node, extractor, delimiter, text_type))

    return new_nodes


def split_nodes_link(nodes):
    extractor = extract_markdown_links
    delimiter = "[{0}]({1})"
    text_type = TextType.LINK
    new_nodes = []
    for node in nodes:
        new_nodes.extend(extract_and_split(node, extractor, delimiter, text_type))

    return new_nodes


def extract_markdown_images(text: str) -> list[str]:
    images = re.findall(r"\!\[(.*?)\]\((.*?)\)", text)
    return images


def extract_markdown_links(text: str) -> list[str]:
    links = re.findall(r"[^!]\[(.*?)\]\((.*?)\)", " " + text)
    return links


def text_to_textnodes(text):
    nodes = [TextNode(text, TextType.TEXT)]
    text_type_splitter = [
        partial(split_nodes_delimiter, delimiter="**", text_type=TextType.BOLD),
        partial(split_nodes_delimiter, delimiter="_", text_type=TextType.ITALIC),
        partial(split_nodes_delimiter, delimiter="`", text_type=TextType.CODE),
        split_nodes_image,
        split_nodes_link,
    ]
    for splitter in text_type_splitter:
        nodes = splitter(nodes)
    return nodes
