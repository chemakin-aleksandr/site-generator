import shutil
from pathlib import Path

from markdown import extract_title, markdown_to_html_node
from textnode import TextNode, TextType

ROOT = Path(__file__).parent.parent
STATIC_DIR = ROOT.joinpath("static")
PUBLIC_DIR = ROOT.joinpath("public")


def read_file(file_path: str | Path):
    with open(file_path, "r") as f:
        data = f.read()

    return data


def write_file(file_path: str | Path, data: str):
    if file_path.parent.exists():
        with open(file_path, "w") as f:
            f.write(data)


def copy_static():
    if PUBLIC_DIR.exists():
        shutil.rmtree(PUBLIC_DIR)

    Path.mkdir(PUBLIC_DIR)
    shutil.copytree(STATIC_DIR, PUBLIC_DIR, dirs_exist_ok=True)


def generage_page(from_path, template_path, dest_path):
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")

    markdown = read_file(from_path)
    template = read_file(template_path)
    html = markdown_to_html_node(markdown).to_html()
    title = extract_title(markdown)
    template = template.replace("{{ Title }}", title)
    template = template.replace("{{ Content }}", html)
    write_file(dest_path, template)


def generate_pages_recursive(
    dir_path_content: Path, template_path: Path, dest_dir_path: Path
):
    for path, dirs, files in dir_path_content.walk():
        for _file in files:
            sub_dir = str(path).replace(str(dir_path_content), "")[1:]
            source_path = path.joinpath(_file)
            dest_path = dest_dir_path.joinpath(sub_dir)
            dest_path.mkdir(parents=True, exist_ok=True)
            dest_path.joinpath(_file).with_suffix(".html")

            generage_page(
                source_path,
                template_path,
                dest_path.joinpath(_file).with_suffix(".html"),
            )


def main():
    copy_static()
    from_path = ROOT.joinpath("content/index.md")
    template_html = ROOT.joinpath("template.html")
    dest_path = PUBLIC_DIR.joinpath("index.html")
    # generage_page(from_path, template_html, dest_path)

    content_path = ROOT.joinpath("content")
    dest_path = PUBLIC_DIR
    generate_pages_recursive(content_path, template_html, dest_path)


if __name__ == "__main__":
    main()
