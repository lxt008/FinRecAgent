#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MinerU 4.x Python SDK 入门示例：单文件 → Markdown + JSON。

用法：
    python main.py document.pdf
    python main.py document.pdf --tier standard --pages 1-5 --ocr-mode txt -o output
    python main.py report.docx --tier flash
    python main.py scan.pdf --tier basic --ocr-mode ocr --format md

说明：
    - 需要 Python 3.11 ~ 3.14，安装：uv pip install -U "mineru>=4.0,<5"
    - PDF 页码从 1 开始、闭区间（如 "1-3"、"1-5,8"），不传默认全部
    - 首次运行会自动下载模型（约 2-3 GB），国内可设 MINERU_MODEL_SOURCE=modelscope
"""
import argparse
from pathlib import Path

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp"}


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="MinerU 文档解析示例：把 PDF / 图片 / Office 文档转换为 Markdown 与 JSON"
    )
    p.add_argument("input", help="输入文件路径，如 document.pdf、scan.png、report.docx")
    p.add_argument("-o", "--output-dir", default="output", help="输出目录（默认 output）")
    p.add_argument(
        "--tier",
        default="standard",
        choices=["flash", "basic", "standard", "advanced"],
        help="解析档位：flash 最快 / basic 小模型 / standard 默认（小模型+VLM）/ advanced 更高精度",
    )
    p.add_argument(
        "--ocr-mode",
        default="auto",
        choices=["auto", "txt", "ocr"],
        help="OCR 模式：txt=直接用 PDF 文本层（最快，文本型 PDF 用），ocr=强制 OCR（扫描件用），auto=自动",
    )
    p.add_argument("--pages", default=None, help='PDF 页码范围（从 1 开始，闭区间），如 "1-5" 或 "1-3,8"；默认全部')
    p.add_argument(
        "--format",
        default="both",
        choices=["md", "json", "both"],
        help="输出内容：md（Markdown）、json（结构化 JSON）、both（默认）",
    )
    return p


def main() -> None:
    args = build_parser().parse_args()

    try:
        from mineru import parse  # 延迟导入：仅 --help 时不需要已安装 mineru
    except ImportError:
        raise SystemExit(
            '未安装 mineru。请先执行：uv pip install -U "mineru>=4.0,<5"（或运行 ./setup.sh）'
        )

    input_path = Path(args.input)
    if not input_path.exists():
        raise SystemExit(f"找不到输入文件：{input_path}")

    suffix = input_path.suffix.lower()
    kwargs = {"tier": args.tier}

    # 图片与 PDF 支持 ocr_mode；Office 等原生文档固定走 flash，不传 PDF 专用参数
    if suffix == ".pdf" or suffix in IMAGE_EXTS:
        kwargs["ocr_mode"] = args.ocr_mode
    if args.pages and suffix == ".pdf":
        kwargs["page_range"] = args.pages

    print(f"开始解析：{input_path}（tier={args.tier}"
          + (f", ocr_mode={args.ocr_mode}" if "ocr_mode" in kwargs else "")
          + (f", page_range={args.pages}" if "page_range" in kwargs else "")
          + "）")
    print("首次运行会下载模型（约 2-3 GB），请耐心等待 ...")

    result = parse(str(input_path), **kwargs)

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = input_path.stem
    md_text = result.markdown() if args.format in ("md", "both") else None

    if args.format in ("md", "both") and md_text is not None:
        md_path = out_dir / f"{stem}.md"
        md_path.write_text(md_text, encoding="utf-8")
        print(f"[OK] Markdown -> {md_path}")

    if args.format in ("json", "both"):
        json_path = out_dir / f"{stem}.json"
        json_path.write_text(result.to_json(), encoding="utf-8")
        print(f"[OK] JSON     -> {json_path}")

    if md_text is not None:
        print("\n--- Markdown 预览（前 300 字符）---")
        print(md_text[:300])


if __name__ == "__main__":
    main()