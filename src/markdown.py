import re
from enum import Enum

from htmlhode import LeafNode, ParentNode
from textnode import (
    TextNode,
    split_nodes_image,
    split_nodes_link,
    text_node_to_html_node,
    text_to_textnodes,
)


class MarkdownParseError(Exception):
    pass


class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "qoute"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"


class Block:
    def __init__(self, text: str, text_type: BlockType):
        self.text = text
        self.text_type = text_type


def markdown_to_blocks(markdown: str):
    blocks = []
    for block in markdown.split("\n\n"):
        block_text = block.strip()
        if block_text:
            blocks.append(block_text)
    return blocks


def block_to_block_type(markdown_block: str):
    if re.match(r"^#{1,6}\s", markdown_block):
        return BlockType.HEADING

    if markdown_block.startswith("```\n") and markdown_block.endswith("```"):
        return BlockType.CODE

    if all(
        [p.startswith("> ") or p.startswith(">") for p in markdown_block.split("\n")]
    ):
        return BlockType.QUOTE

    if all([p.startswith("- ") for p in markdown_block.split("\n")]):
        return BlockType.UNORDERED_LIST

    if all(
        [p.startswith(f"{i + 1}. ") for i, p in enumerate(markdown_block.split("\n"))]
    ):
        return BlockType.ORDERED_LIST

    return BlockType.PARAGRAPH


def markdown_to_html_node(markdown: str):
    markdown_blocks: list[str] = markdown_to_blocks(markdown)
    html_nodes = []
    for block in markdown_blocks:
        block_type = block_to_block_type(block)
        if block_type is BlockType.PARAGRAPH:
            tag = "p"
            text = block.replace("\n", " ").strip()
            text_nodes = text_to_textnodes(text)
            node = LeafNode(
                tag, " ".join([text_node_to_html_node(n).to_html() for n in text_nodes])
            )
        elif block_type is BlockType.HEADING:
            heading = block.split(" ", 1)[0]
            n = len(heading)
            tag = f"h{n}"
            text = block.replace(heading, "").strip()
            text_nodes = text_to_textnodes(text)
            node = LeafNode(
                tag, " ".join([text_node_to_html_node(n).to_html() for n in text_nodes])
            )

        elif block_type is BlockType.CODE:
            tag = "code"
            text = block.replace("```\n", "").replace("```", "").strip()
            node = ParentNode(
                "pre",
                [LeafNode(tag, text)],
            )
        elif block_type is BlockType.QUOTE:
            tag = "blockquote"
            text = ""
            for line in block.split("\n"):
                text += line.replace(">", "", 1).strip() + "\n"
            node = LeafNode(tag, text)
        elif block_type is BlockType.UNORDERED_LIST:
            list_childrends = []
            for item in block.split("\n"):
                tag = "li"
                text = item.replace("- ", "")
                text_nodes = text_to_textnodes(text)
                # text_nodes = split_nodes_image(text_nodes)
                # text_nodes = split_nodes_link(text_nodes)
                html = " ".join(
                    [text_node_to_html_node(n).to_html() for n in text_nodes]
                )
                node = LeafNode(
                    "li",
                    html,
                )
                list_childrends.append(node)
            node = ParentNode("ul", list_childrends)
        elif block_type is BlockType.ORDERED_LIST:
            list_childrends = []
            for i, item in enumerate(block.split("\n")):
                tag = "li"
                text = item.replace(f"{i + 1}. ", "")
                text_nodes = text_to_textnodes(text)
                html = " ".join(
                    [text_node_to_html_node(n).to_html() for n in text_nodes]
                )
                list_childrends.append(LeafNode("li", html))

            node = ParentNode("ol", list_childrends)

        html_nodes.append(node)
    main_html_block = ParentNode("div", html_nodes)
    return main_html_block


def extract_title(markdown: str):
    if not markdown.startswith("# "):
        raise MarkdownParseError(f"Can't extract title from: {markdown}")
    first_line = markdown.split("\n")[0]
    return first_line.replace("# ", "", count=1).strip()
