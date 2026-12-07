#!/usr/bin/env python3
import sys
sys.path.insert(0, "/Applications/DSH Desktop.app/Contents/Resources/office-runtime/primary-runtime/dependencies/python/lib/python3.12/site-packages")

from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
import os

TEMPLATE_PATH = "/Users/yuansunming/Library/Containers/com.tencent.xinWeChat/Data/Documents/xwechat_files/wxid_d4njy7hvwrzq22_6cf2/msg/file/2026-11/\u300a\u6df1\u5ea6\u5b66\u4e60\u300b\u8bfe\u7a0b\u62a5\u544a\u6a21\u677f_\u6df1\u5ea6\u5b66\u4e60.docx"
OUTPUT_PATH = "/Users/yuansunming/Desktop/deep learning/\u300a\u6df1\u5ea6\u5b66\u4e60\u300b\u8bfe\u7a0b\u62a5\u544a_\u5fc3\u7406Agent\u591a\u6a21\u6001\u98ce\u9669\u8bc6\u522b\u4e0e\u8868\u60c5\u5206\u7c7b.docx"
FIGURES_DIR = "/Users/yuansunming/Desktop/deep learning/report_figures"

doc = Document(TEMPLATE_PATH)

section_indices = {}
for i, p in enumerate(doc.paragraphs):
    text = p.text.strip()
    for name in ["\u9009\u9898\u80cc\u666f", "\u5f00\u53d1\u73af\u5883", "\u6570\u636e\u5904\u7406", "\u6a21\u578b\u8bbe\u8ba1", "\u6a21\u578b\u8bad\u7ec3", "\u6a21\u578b\u8bc4\u6d4b", "\u8bfe\u7a0b\u611f\u60f3", "\u53c2\u8003\u6587\u732e"]:
        if text == name:
            section_indices[name] = i

print(f"Found sections: {section_indices}")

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

# Content data stored in a separate JSON to avoid quoting issues
import json
content_file = "/Users/yuansunming/Desktop/deep learning/report_content.json"
with open(content_file, "r", encoding="utf-8") as f:
    all_content = json.load(f)

for section_name, content_lines in all_content.items():
    print(f"Filling section: {section_name}")
    replace_section_content(doc, section_name, content_lines)

doc.save(OUTPUT_PATH)
print(f"\nDone! Saved to: {OUTPUT_PATH}")
print(f"File size: {os.path.getsize(OUTPUT_PATH) / 1024:.1f} KB")
