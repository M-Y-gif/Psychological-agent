#!/usr/bin/env python3
import sys
sys.path.insert(0, "/Applications/DSH Desktop.app/Contents/Resources/office-runtime/primary-runtime/dependencies/python/lib/python3.12/site-packages")

from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
import json
import os

FIGURES_DIR = "/Users/yuansunming/Desktop/deep learning/report_figures"

DL_TEMPLATE = "/Users/yuansunming/Library/Containers/com.tencent.xinWeChat/Data/Documents/xwechat_files/wxid_d4njy7hvwrzq22_6cf2/msg/file/2026-11/\u300a\u6df1\u5ea6\u5b66\u4e60\u300b\u8bfe\u7a0b\u62a5\u544a\u6a21\u677f_\u6df1\u5ea6\u5b66\u4e60.docx"
LLM_TEMPLATE = "/Users/yuansunming/Library/Containers/com.tencent.xinWeChat/Data/Documents/xwechat_files/wxid_d4njy7hvwrzq22_6cf2/msg/file/2026-11/\u300a\u6df1\u5ea6\u5b66\u4e60\u300b\u8bfe\u7a0b\u62a5\u544a\u6a21\u677f_\u5927\u6a21\u578b.docx"

DL_OUTPUT = "/Users/yuansunming/Desktop/deep learning/\u300a\u6df1\u5ea6\u5b66\u4e60\u300b\u8bfe\u7a0b\u62a5\u544a_\u6df1\u5ea6\u5b66\u4e60\u65b9\u5411_BERT\u4e0eCNN\u6a21\u578b\u8bad\u7ec3.docx"
LLM_OUTPUT = "/Users/yuansunming/Desktop/deep learning/\u300a\u6df1\u5ea6\u5b66\u4e60\u300b\u8bfe\u7a0b\u62a5\u544a_\u5927\u6a21\u578b\u65b9\u5411_\u591a\u6a21\u6001AgenticRAG\u5fc3\u7406Agent.docx"


def replace_section_content(doc, section_title, new_content):
    found_section = False
    content_paragraphs = []
    for i, p in enumerate(doc.paragraphs):
        if p.text.strip() == section_title:
            found_section = True
            continue
        if found_section:
            if p.style and p.style.name and "Heading" in p.style.name:
                break
            content_paragraphs.append((i, p))
    if not content_paragraphs:
        print(f"  WARNING: No content paragraphs found after '{section_title}'")
        return
    first_idx, first_p = content_paragraphs[0]
    for idx, p in content_paragraphs[1:]:
        p._element.getparent().remove(p._element)
    first_p.clear()
    if new_content:
        first_p.text = new_content[0]
    current_element = first_p._element
    for line in new_content[1:]:
        new_p_element = current_element.makeelement(qn("w:p"), {})
        current_element.addnext(new_p_element)
        new_para = Paragraph(new_p_element, first_p._parent)
        if line.startswith("[IMG:"):
            parts = line[5:-1].split(":")
            img_file = parts[0]
            img_width = float(parts[1]) if len(parts) > 1 else 5.5
            img_caption = parts[2] if len(parts) > 2 else ""
            img_path = os.path.join(FIGURES_DIR, img_file)
            if os.path.exists(img_path):
                run = new_para.add_run()
                run.add_picture(img_path, width=Inches(img_width))
                new_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if img_caption:
                cap_element = new_p_element.makeelement(qn("w:p"), {})
                new_p_element.addnext(cap_element)
                cap_para = Paragraph(cap_element, first_p._parent)
                cap_para.text = img_caption
                cap_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                current_element = cap_element
                continue
        elif line.startswith("**") and line.endswith("**"):
            run = new_para.add_run(line.strip("*"))
            run.bold = True
        else:
            new_para.text = line
        current_element = new_p_element


def generate_report(template_path, output_path, content_json_path, section_names):
    print(f"\n{'='*60}")
    print(f"Generating: {os.path.basename(output_path)}")
    print(f"Template: {os.path.basename(template_path)}")
    print(f"{'='*60}")

    doc = Document(template_path)

    # Find section indices
    section_indices = {}
    for i, p in enumerate(doc.paragraphs):
        text = p.text.strip()
        for name in section_names:
            if text == name:
                section_indices[name] = i
    print(f"Found sections: {list(section_indices.keys())}")

    # Load content
    with open(content_json_path, "r", encoding="utf-8") as f:
        all_content = json.load(f)

    # Fill each section
    for section_name in section_names:
        if section_name in all_content:
            print(f"  Filling: {section_name} ({len(all_content[section_name])} lines)")
            replace_section_content(doc, section_name, all_content[section_name])
        else:
            print(f"  SKIP: {section_name} (no content)")

    doc.save(output_path)
    size_kb = os.path.getsize(output_path) / 1024
    print(f"  Saved: {output_path} ({size_kb:.1f} KB)")


# ============================================================
# Generate Deep Learning Report
# ============================================================
dl_sections = [
    "\u9009\u9898\u80cc\u666f",      # 选题背景
    "\u5f00\u53d1\u73af\u5883",      # 开发环境
    "\u6570\u636e\u5904\u7406",      # 数据处理
    "\u6a21\u578b\u8bbe\u8ba1",      # 模型设计
    "\u6a21\u578b\u8bad\u7ec3",      # 模型训练
    "\u6a21\u578b\u8bc4\u6d4b",      # 模型评测
    "\u8bfe\u7a0b\u611f\u60f3",      # 课程感想
    "\u53c2\u8003\u6587\u732e",      # 参考文献
]

generate_report(
    DL_TEMPLATE, DL_OUTPUT,
    "/Users/yuansunming/Desktop/deep learning/dl_report_content.json",
    dl_sections
)

# ============================================================
# Generate LLM/Agent Report
# ============================================================
llm_sections = [
    "\u9009\u9898\u80cc\u666f",              # 选题背景
    "\u5f00\u53d1\u73af\u5883\u4e0e\u6280\u672f\u6808",  # 开发环境与技术栈
    "\u6570\u636e\u4e0e\u77e5\u8bc6\u5e93\u5904\u7406",  # 数据与知识库处理
    "\u7cfb\u7edf\u67b6\u6784",              # 系统架构
    "\u65b9\u6848\u8bbe\u8ba1\u4e0e\u5b9e\u73b0\u8fc7\u7a0b",  # 方案设计与实现过程
    "\u8bc4\u6d4b\u5206\u6790",              # 评测分析
    "\u8bfe\u7a0b\u611f\u60f3",              # 课程感想
    "\u53c2\u8003\u6587\u732e",              # 参考文献
]

generate_report(
    LLM_TEMPLATE, LLM_OUTPUT,
    "/Users/yuansunming/Desktop/deep learning/llm_report_content.json",
    llm_sections
)

print("\n\nAll reports generated successfully!")
