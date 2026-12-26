import argparse
import json
import re
import uuid
from pathlib import Path


def edit(text, name):
    newline = "\r\n" if "\r\n" in text else "\n"
    lines = text.splitlines(True)
    entry = "  display_name: " + json.dumps(name, ensure_ascii=False)
    inside = seen = False
    insert = replace = None
    for index, line in enumerate(lines):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if "\t" in line or re.search(r"^\s*(?:<<:|['\"]|[&*!])", line):
            raise ValueError("复杂 YAML，需人工核查")
        if not line.startswith(" "):
            if not re.match(r"^[\w-]+:", line):
                raise ValueError("无法识别顶层字段")
            inside = line.startswith("interface:")
            if inside:
                if seen or not re.fullmatch(r"interface: *(?:#.*)?", line.rstrip()):
                    raise ValueError("重复或非块式 interface")
                seen = True
                insert = index + 1
        elif inside:
            if not re.match(r"  (?:[\w-]+:|  )", line):
                raise ValueError("非标准缩进")
            if line.startswith("  display_name:"):
                match = re.fullmatch(r"""  display_name: *("(?:\\.|[^"\\])*"|'(?:''|[^'])*'|[^#&*!|>{}\[\]'"]*?)( *#.*)?""", line.rstrip())
                if replace is not None or not match:
                    raise ValueError("显示名格式不明确")
                replace = index
                entry += match[2] or ""
            elif replace == index - 1 and line.startswith("    "):
                raise ValueError("多行显示名")
    if replace is not None:
        lines[replace] = entry + lines[replace][len(lines[replace].rstrip("\r\n")):]
    elif seen:
        lines[insert-1] = lines[insert-1].rstrip("\r\n") + newline
        lines.insert(insert, entry + newline)
    else:
        return text + (newline if text and not text.endswith("\n") else "") + "interface:" + newline + entry + newline
    return "".join(lines)


def rename(root, folder, name, apply):
    if not re.fullmatch(r"[\w-]+", folder) or not name.strip() or not name.isprintable():
        raise ValueError("无效目录或名称")
    target = root / folder
    path = target / "agents" / "openai.yaml"
    if path.resolve() != path or not (target / "SKILL.md").is_file():
        raise ValueError("目标路径有链接或缺少 SKILL.md")
    old = path.read_bytes() if path.exists() else None
    encoding = "utf-8-sig" if (old or b"").startswith(b"\xef\xbb\xbf") else "utf-8"
    new = edit((old or b"").decode(encoding), name).encode(encoding)
    print(path, name, "相同" if new == old else "变更")
    if not apply or old == new:
        return
    path.parent.mkdir(exist_ok=True)
    tag = uuid.uuid4().hex
    temp = path.with_suffix("." + tag + ".tmp")
    try:
        temp.write_bytes(new)
        if old is None:
            path.hardlink_to(temp)
            print("新建", path)
        else:
            backup = path.with_suffix(".yaml." + tag + ".bak")
            backup.write_bytes(old)
            print("备份", backup)
            if backup.read_bytes() != old or path.read_bytes() != old:
                raise RuntimeError("文件已变化或备份失败")
            temp.replace(path)
        if path.read_bytes() != new:
            raise RuntimeError("写后核验失败")
    finally:
        temp.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder")
    parser.add_argument("name")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    rename(args.root.expanduser().resolve(), args.folder, args.name, args.apply)

