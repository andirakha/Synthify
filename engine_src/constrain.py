import yaml
import os
import google.generativeai as genai
from dotenv import load_dotenv

# File ini sekarang hanya mengekspos fungsi helper
# Logika 'run' dan 'input()' dipindahkan ke API

def clean_ai_response(text):
    """Membersihkan output AI dari markdown '```yaml'."""
    text = text.strip()
    if text.startswith("```yaml"):
        text = text[7:]
    if text.endswith("```"):
        text = text[:-3]
    return text.strip()

def build_gen_prompt(base_config_str, user_request):
    """
    (Panggilan 1) Membangun prompt untuk MENGHASILKAN YAML 
    dari bahasa manusia.
    """
    return f"""
Translate the user's natural language request into a valid SDV 'constraints' YAML block.
Base the column names on the 'BASE CONFIG'.
Only output the 'constraints:' block and nothing else. Do not add any other text.

BASE CONFIG:
---
{base_config_str}
---

USER REQUEST:
"{user_request}"

YAML OUTPUT:
"""

def build_summary_prompt(constraints_yaml_str):
    """
    (Panggilan 2) Membangun prompt untuk MENGHASILKAN RANGKUMAN
    dari YAML.
    """
    return f"""
Anda adalah asisten AI yang bertugas merangkum (summarize) blok constraint YAML teknis 
menjadi bahasa manusia yang mudah dibaca dalam Bahasa Indonesia.

BLOK CONSTRAINTS YAML:
---
{constraints_yaml_str}
---

TUGAS ANDA:
1. Baca blok YAML di atas.
2. Tulis rangkuman poin-poin singkat dalam Bahasa Indonesia yang menjelaskan aturan-aturan tersebut.
3. Mulailah rangkuman Anda dengan "Batasan/Constraint yang ditambahkan:".
4. JANGAN tambahkan teks lain atau basa-basi.
"""