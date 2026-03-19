class HTMLNode:
    def __init__(
        self,
        tag: str | None = None,
        value: str | None = None,
        children: list["HTMLNode"] | None = None,
        props: dict[str, str] | None = None,
    ) -> None:
        self.tag = tag
        self.value = value
        self.children = children
        self.props = props

    def to_html(self):
        raise NotImplementedError()

    def props_to_html(self) -> str:
        props = ""
        if not self.props:
            return props

        props_array = []

        for prop, value in self.props.items():
            props_array.append(f'{prop}="{value}"')

        props = " ".join(props_array)

        return props

    def __repr__(self) -> str:
        return f"HTMLNode({self.tag}, {self.value}, {self.children}, {self.props})"


class LeafNode(HTMLNode):
    def __init__(
        self, tag: str, value: str, props: dict[str, str] | None = None
    ) -> None:
        super().__init__(tag, value, None, props)

    def to_html(self):
        props = ""
        if self.props:
            props = " " + self.props_to_html()
        value = ""
        if self.value:
            value = self.value
        html = value.strip()

        if self.tag:
            html = f"<{self.tag}{props}>{value}</{self.tag}>"

        return html

    def __repr__(self) -> str:
        tag = "None" if self.tag is None else f'"{self.tag}"'
        value = "None" if self.value is None else f'"{self.value}"'
        return f"LeafNode({tag}, {value}, {self.props})"


class ParentNode(HTMLNode):
    def __init__(
        self,
        tag: str,
        children: list["HTMLNode"],
        props: dict[str, str] | None = None,
    ) -> None:

        super().__init__(tag, children=children, props=props)

    def to_html(self):
        if not self.tag:
            raise ValueError("Tag is not set or empty")

        if not self.children:
            raise ValueError("Children are not set or empty")

        html = ""
        for chaild in self.children:
            html += chaild.to_html()
        html = f"<{self.tag}>{html}</{self.tag}>"

        return html
