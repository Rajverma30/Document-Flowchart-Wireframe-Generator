from flask import Flask, render_template, request, redirect, url_for, session, make_response, send_from_directory, jsonify
import os
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime
import shutil
import pdfkit
from dotenv import load_dotenv
import re
from typing import Optional, Tuple
import requests
import base64
from openai import OpenAI
import json
import os
import glob
from dotenv import load_dotenv
import openai
from PIL import Image, ImageDraw, ImageFont
from bs4 import BeautifulSoup, Tag
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx import Document
from docx.shared import Inches, Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from lxml import etree
import io
import re
import json
import hashlib
from difflib import SequenceMatcher
# ------------------ Load Environment Variables ------------------
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "change_this_in_prod")
EXCALIDRAW_JSON = {
    "type": "excalidraw",
    "version": 2,
    "source": "https://excalidraw.com",
    "elements": [
        {
            "id": "rect1",
            "type": "rectangle",
            "x": 20,
            "y": 20,
            "width": 760,
            "height": 60,
            "angle": 0,
            "strokeColor": "#000000",
            "backgroundColor": "#f8f9fa",
            "fillStyle": "solid",
            "strokeWidth": 1,
            "strokeStyle": "solid",
            "roughness": 1,
            "opacity": 100
        },
        {
            "id": "text1",
            "type": "text",
            "x": 40,
            "y": 35,
            "text": "Github",
            "fontSize": 20,
            "fontFamily": 1
        }
    ],
    "appState": {}
}
@app.route('/')
def index():
    if session.get('logged_in'):
        user_email = session.get('user_email')
        user_credits = get_user_credits(user_email)
        session['user_credits'] = user_credits # Update session with current credits
        return render_template("index.html", excalidraw_json=EXCALIDRAW_JSON)
    return redirect(url_for('login'))
# ------------------ Upload Config ------------------
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'txt'}
# ------------------ OpenAI API Setup ------------------
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    print("⚠ WARNING: OPENAI_API_KEY not set. AI features will not work.")
# print(f"Using OpenAI API Key: {OPENAI_API_KEY}")
# ------------------ PDFkit Configuration ------------------
path_wkhtmltopdf = r"C:/Program Files/wkhtmltopdf/bin/wkhtmltopdf.exe"
config = pdfkit.configuration(wkhtmltopdf=path_wkhtmltopdf)
# ----------------------------------------------------------
# ------------------ Utility Functions ------------------
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
def get_user_upload_folder():
    user_email = session.get('user_email', 'anonymous')
    safe_email = user_email.replace('@', '_at_').replace('.', '_dot_')
    date_str = datetime.now().strftime('%Y%m%d')
    folder_path = os.path.join(app.config['UPLOAD_FOLDER'], safe_email, date_str)
    os.makedirs(folder_path, exist_ok=True)
    return folder_path
def read_text_preview(filepath, max_chars=8000):
    if filepath is None:
        return ""
    try:
        ext = filepath.lower().rsplit('.', 1)[-1]
        if ext == 'txt':
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read(max_chars)
        elif ext == 'pdf':
            try:
                from PyPDF2 import PdfReader
                reader = PdfReader(filepath)
                text = []
                pages_to_read = min(3, len(reader.pages))
                for i in range(pages_to_read):
                    try:
                        page = reader.pages[i]
                        page_text = page.extract_text() or ""
                        text.append(page_text)
                    except Exception:
                        continue
                return "\n".join(text)[:max_chars]
            except Exception as e:
                print(f"PDF reading error: {e}")
                return None
        elif ext == 'docx':
            try:
                from docx import Document
                doc = Document(filepath)
                text = [p.text for p in doc.paragraphs]
                return "\n".join(text)[:max_chars]
            except Exception as e:
                print(f"DOCX reading error: {e}")
                return None
        elif ext == 'doc':
            # For .doc, you might need antiword or other tools; skipping for now or warn
            print("DOC files are not supported for preview.")
            return None
    except Exception as e:
        print(f"File reading error: {e}")
        return None
    return None
def wkhtmltopdf_installed():
    return shutil.which("wkhtmltopdf") is not None
# ------------------ Downloads Helpers ------------------
def _safe_name(name: str) -> str:
    nm = (name or "").strip() or "untitled"
    return secure_filename(nm) or "untitled"
def get_download_folder_for(name: str) -> str:
    base = os.path.join('downloads')
    os.makedirs(base, exist_ok=True)
    folder = os.path.join(base, _safe_name(name))
    os.makedirs(folder, exist_ok=True)
    return folder
def write_text_file(folder: str, filename: str, content: str):
    try:
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, filename)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content or "")
    except Exception as e:
        print(f"Error writing file: {e}")
    finally:
        return path
def _with_type_suffix(title: str, doc_type: str, filename: str = None) -> str:
    """Return a title that always ends with the doc_type (e.g., 'Name BRD').
    If title is empty, use filename (without extension) as the base.
    Avoid duplicating the type if it's already present as a suffix (case-insensitive).
    """
    base = (title or "").strip()
    if not base and filename:
        try:
            base = os.path.splitext(filename)[0]
        except Exception:
            base = ""
    base = base or "Document"
    dt = (doc_type or "").strip()
    if dt and base.lower().endswith(dt.lower()):
        return base
    return f"{base} {dt}".strip()


def _strip_doc_type_suffix(title: str, doc_type: Optional[str] = None) -> str:
    """Remove known document-type suffixes from the supplied title."""
    base = (title or "").strip()
    if not base:
        return ""

    suffixes = {
        "business requirements document",
        "project overview document",
        "project overview",
        "overview document",
        "overview",
        "software requirements specification",
        "system requirements specification",
        "functional requirements specification",
        "brd",
        "srs",
        "frs",
        "document",
    }
    if doc_type:
        suffixes.add(doc_type.strip().lower())

    lowered = base.lower()
    changed = True
    while changed and lowered:
        changed = False
        for suff in suffixes:
            suff = suff.strip()
            if not suff:
                continue
            if lowered.endswith(suff):
                cut_idx = len(base) - len(suff)
                # Trim any separator before suffix
                while cut_idx > 0 and base[cut_idx - 1] in " -_|:–—":
                    cut_idx -= 1
                base = base[:cut_idx].rstrip(" -_|:–—")
                lowered = base.lower()
                changed = True
                break
    return base.strip()
def _is_generic_title(t: str) -> bool:
    if not t:
        return True
    low = t.strip().lower()
    return low in ("untitled document", "untitled", "document")
def _compute_final_title(current_title: str, doc_type: str, filename: str, full_content: str, description: str) -> str:
    """Derive the best title using AI/content/description/filename and ensure suffix."""
    title = (current_title or "").strip()
    # If generic or empty, try AI from content first
    if _is_generic_title(title):
        src_text = (full_content or "").strip()
        if src_text:
            try:
                ai_title, _ = generate_title_summary(src_text, doc_type)
                if not _is_generic_title(ai_title):
                    title = ai_title.strip()
            except Exception:
                pass
    # If still generic, try AI from description
    if _is_generic_title(title) and (description or "").strip():
        try:
            ai_title, _ = generate_title_summary(description.strip(), doc_type)
            if not _is_generic_title(ai_title):
                title = ai_title.strip()
        except Exception:
            pass
    # If still generic, use filename stem
    if _is_generic_title(title) and filename:
        try:
            stem = os.path.splitext(filename)[0]
            if stem and stem.strip():
                title = stem.strip()
        except Exception:
            pass
    # If still generic, use leading words from description
    if _is_generic_title(title) and (description or "").strip():
        words = [w for w in re.sub(r"[^A-Za-z0-9\s_-]", "", description).split() if w]
        if words:
            title = " ".join(words[:6]).strip()
    # Fallback
    if _is_generic_title(title):
        title = "Generated"
    # Append suffix
    return _with_type_suffix(title, doc_type, filename)
def copy_file_to_folder(src_path: str, dest_folder: str):
    try:
        os.makedirs(dest_folder, exist_ok=True)
        if os.path.isfile(src_path):
            shutil.copy2(src_path, dest_folder)
            return True
    except Exception as _:
        return False
    return False
def read_text_if_exists(path: str) -> Optional[str]:
    try:
        if path and os.path.isfile(path):
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
    except Exception:
        return None
    return None
# ------------------ Admin: Generated Cache Management ------------------
@app.route('/admin/database')
def admin_database_list():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    user_email = session.get('user_email')
    if not is_admin(user_email):
        return "Access denied. Admin privileges required.", 403
    q = (request.args.get('q') or '').strip()
    gen_type = (request.args.get('type') or '').strip()
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        sql = "SELECT id, fingerprint, user_email, generation_type, title, description, extra, created_at FROM generated_cache"
        params = []
        filters = []
        if q:
            filters.append("(title LIKE ? OR description LIKE ?)")
            params.extend([f"%{q}%", f"%{q}%"])
        if gen_type:
            filters.append("generation_type = ?")
            params.append(gen_type)
        if filters:
            sql += " WHERE " + " AND ".join(filters)
        sql += " ORDER BY datetime(created_at) DESC"
        c.execute(sql, params)
        rows = c.fetchall()
    finally:
        conn.close()
    entries = []
    for r in rows:
        _id, fp, user_email, gtype, title, desc, extra, created_at = r
        try:
            extra_json = json.loads(extra) if extra else {}
        except Exception:
            extra_json = {}
        doc_type = (extra_json.get('doc_type') or '').strip()
        entries.append({
            'id': _id,
            'fingerprint': fp,
            'user_email': user_email,
            'generation_type': gtype,
            'title': title,
            'description': desc,
            'doc_type': doc_type,
            'created_at': created_at
        })
    return render_template('admin_database.html', entries=entries, q=q, gen_type=gen_type)
@app.route('/admin/database/edit/<int:item_id>')
def admin_database_edit(item_id: int):
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    user_email = session.get('user_email')
    if not is_admin(user_email):
        return "Access denied. Admin privileges required.", 403
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute("SELECT id, generation_type, title, description, extra, content, created_at FROM generated_cache WHERE id = ?", (item_id,))
        row = c.fetchone()
        if not row:
            return "Not found", 404
        _id, gtype, title, desc, extra, content, created_at = row
        try:
            extra_json = json.loads(extra) if extra else {}
        except Exception:
            extra_json = {}
    finally:
        conn.close()
    return render_template('admin_database_edit.html', item={
        'id': _id,
        'generation_type': gtype,
        'title': title,
        'description': desc,
        'extra': extra_json,
        'content': content,
        'created_at': created_at
    })
def _sync_downloads_after_update(generation_type: str, title: str, extra: dict, content: str):
    try:
        if generation_type == 'Document':
            doc_type = (extra.get('doc_type') or 'DEFAULT') if isinstance(extra, dict) else 'DEFAULT'
            dl_base = get_download_folder_for(title or "Document")
            dl_folder = os.path.join(dl_base, _safe_name(doc_type))
            type_part = (_safe_name(doc_type)).lower()
            write_text_file(dl_folder, f"{_safe_name(title or 'document')}_{type_part}.txt", content)
        elif generation_type == 'Flowchart':
            dl_folder = get_download_folder_for(title or "Flowchart")
            write_text_file(dl_folder, f"{_safe_name(title or 'flowchart')}_mermaid.txt", content)
        elif generation_type == 'Wireframe':
            dl_folder = get_download_folder_for(title or "Wireframe")
            write_text_file(dl_folder, f"{_safe_name(title or 'wireframe')}_mermaid.txt", content)
        elif generation_type == 'WebsiteWireframes':
            dl_folder = get_download_folder_for(title or "Website Wireframes")
            # content is JSON manifest
            write_text_file(dl_folder, "wireframes_manifest.json", content)
    except Exception:
        pass
@app.route('/admin/database/update/<int:item_id>', methods=['POST'])
def admin_database_update(item_id: int):
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    user_email = session.get('user_email')
    if not is_admin(user_email):
        return "Access denied. Admin privileges required.", 403
    new_content = request.form.get('content', '')
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute("SELECT generation_type, title, extra FROM generated_cache WHERE id = ?", (item_id,))
        row = c.fetchone()
        if not row:
            conn.close()
            return "Not found", 404
        gtype, title, extra = row
        c.execute("UPDATE generated_cache SET content = ? WHERE id = ?", (new_content, item_id))
        conn.commit()
    finally:
        conn.close()
    try:
        extra_json = json.loads(extra) if extra else {}
    except Exception:
        extra_json = {}
    _sync_downloads_after_update(gtype, title, extra_json, new_content)
    return redirect(url_for('admin_database_edit', item_id=item_id))
@app.route('/admin/database/delete/<int:item_id>', methods=['POST'])
def admin_database_delete(item_id: int):
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    user_email = session.get('user_email')
    if not is_admin(user_email):
        return "Access denied. Admin privileges required.", 403
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute("DELETE FROM generated_cache WHERE id = ?", (item_id,))
        conn.commit()
    finally:
        conn.close()
    return redirect(url_for('admin_database_list'))
# ------------------ OpenAI Helper ------------------
def openai_generate(prompt, retries=2, model_name="gpt-5"):
    if not OPENAI_API_KEY:
        return "[ERROR] OPENAI_API_KEY not set."
    # Use real OpenAI API for wireframe generation
    if "wireframe" in prompt.lower():
        try:
            # Enhanced prompt for better wireframe generation
            wireframe_prompt = f"""
Generate a detailed Excalidraw JSON wireframe based on this description: {prompt}
Create a realistic website wireframe with proper layout, colors, and elements. Return ONLY valid JSON in this exact format:
{{
  "type": "excalidraw",
  "version": 2,
  "elements": [
    {{"id": "element1", "type": "rectangle", "x": 30, "y": 30, "width": 740, "height": 60, "strokeColor": "#333", "backgroundColor": "#f8f9fa"}},
    {{"id": "text1", "type": "text", "x": 50, "y": 55, "text": "Website Title", "fontSize": 18, "fontFamily": 1, "strokeColor": "#333", "backgroundColor": "transparent"}}
  ],
  "appState": {{"viewBackgroundColor": "#ffffff"}}
}}
Requirements:
- Use appropriate colors for the website theme
- Include header, navigation, main content, sidebar (if needed), footer
- Position elements properly (no overlapping)
- Use realistic content and proper spacing
- Make text visible on backgrounds (white text on dark, dark text on light)
- Include at least 8-15 elements for a complete layout
"""
       
            response = client.chat.completions.create(
                model=model_name,
                messages=[{"role": "user", "content": wireframe_prompt}]
            )
            result = response.choices[0].message.content.strip()
       
            if result:
                # Clean the response to extract only JSON
                json_match = re.search(r'\{.*\}', result, re.DOTALL)
                if json_match:
                    return json_match.group(0)
                else:
                    return result
            else:
                return "[ERROR] No response from OpenAI API"
           
        except Exception as e:
            print(f"OpenAI API Error: {str(e)}")
            return f"[ERROR] OpenAI API failed: {str(e)}"
    # For non-wireframe requests, use normal OpenAI generation
    try:
        last_error = None
        for attempt in range(max(1, retries)):
            try:
                response = client.chat.completions.create(
                    model=model_name,
                    messages=[{"role": "user", "content": prompt}]
                )
                text = response.choices[0].message.content.strip()
                if text:
                    return text
            except Exception as e:
                last_error = e
        if last_error:
            return f"[OpenAI API Error] {str(last_error)}"
        return "[OpenAI] No valid text returned."
    except Exception as e:
        return f"[OpenAI Init Error] {str(e)}"
# Removed hardcoded templates - now using real OpenAI generation
# ------------------ Mermaid extraction & validation ------------------
# ---------- v11-safe helpers ----------
import re
_MERMAID_FENCE_RE = re.compile(r"```(?:\s*mermaid)?\s*\n(?P<code>.*?)\n```", re.IGNORECASE | re.DOTALL)
_FLOW_START_RE = re.compile(r"^\s*(flowchart\s+(?:TD|TB|BT|LR|RL)\b[\s\S]*)", re.IGNORECASE | re.MULTILINE)
def _normalize_mermaid(code: str) -> str:
    if not code:
        return code
    return code.replace("&gt;", ">").replace("&lt;", "<").replace("&amp;", "&").strip()
def _strip_fences(code: str) -> str:
    if not code:
        return code
    if code.startswith("```"):
        code = re.sub(r"^```(?:\s*mermaid)?\s*\n", "", code, flags=re.IGNORECASE)
        code = re.sub(r"\n```$", "", code, flags=re.IGNORECASE)
    return code
def _ensure_flowchart_header(code: str) -> str:
    lines = code.strip().splitlines()
    first = lines[0].strip().lower() if lines else ""
    if first.startswith("graph "):
        rest = "\n".join(lines[1:])
        dir_tok = "TD"
        low = first
        if " tb" in low: dir_tok = "TB"
        elif " bt" in low: dir_tok = "BT"
        elif " lr" in low: dir_tok = "LR"
        elif " rl" in low: dir_tok = "RL"
        return f"flowchart {dir_tok}\n{rest}"
    if not first.startswith("flowchart "):
        return "flowchart TD\n" + code
    return code
def _v11_safe(code: str) -> str:
    code = _strip_fences(_normalize_mermaid(code))
    code = _ensure_flowchart_header(code)
    # guard against left arrows and malformed dotted edges
    code = re.sub(r"(<--)\s*", "--> ", code)
    code = re.sub(r"(?<!-)\.\->", "-.->", code)
    code = re.sub(r"\s*-\.\->\s*", " -.-> ", code)
    return code
def _extract_mermaid_only(text: str):
    if not text or not isinstance(text, str):
        return None
    m = _MERMAID_FENCE_RE.search(text)
    if m and ('flowchart' in m.group("code") or 'graph' in m.group("code")):
        return m.group("code").strip()
    m = _FLOW_START_RE.search(text)
    if m:
        return m.group(1).strip()
    return None
def _basic_mermaid_validate(code: str):
    if not code or not isinstance(code, str):
        return False, "Empty Mermaid code."
    code = _v11_safe(code)
    lines = code.strip().splitlines()
    head = lines[0].strip().lower() if lines else ""
    if not (head.startswith("flowchart ") and any(d in head for d in ("td","tb","bt","lr","rl"))):
        return False, "Mermaid must start with 'flowchart' and TD/TB/BT/LR/RL."
    if ("-->" in code) or ("-.->" in code):
        return True, None
    return False, "No visible edges ('-->' or '-.->')."
def _clean_mermaid_code(mermaid_code: str) -> str:
    """Clean and fix common Mermaid syntax issues"""
    if not mermaid_code:
        return mermaid_code
    # Fix any double curly braces to single curly braces for decisions
    mermaid_code = mermaid_code.replace('{{', '{').replace('}}', '}')
    # Remove any HTML entities or special characters that might cause issues
    mermaid_code = mermaid_code.replace('&amp;', '&')
    mermaid_code = mermaid_code.replace('&lt;', '<')
    mermaid_code = mermaid_code.replace('&gt;', '>')
    mermaid_code = mermaid_code.replace('&quot;', '"')
    # Ensure proper line breaks
    mermaid_code = mermaid_code.replace('\r\n', '\n').replace('\r', '\n')
    # Remove any trailing whitespace or extra characters
    mermaid_code = mermaid_code.strip()
    return mermaid_code
def _fallback_mermaid(description: str):
    """Generate a detailed flowchart for any topic when AI generation fails"""
    topic = (description or "Business Process").strip()
    # Create a comprehensive flowchart template based on common process types
    if any(word in topic.lower() for word in ['login', 'user', 'authentication', 'sign']):
        return """flowchart TD
    A([Start]) --> B[User arrives at login page]
    B --> C[User enters email/username]
    C --> D[User enters password]
    D --> E{Validate credentials?}
    E -->|Yes| F[Login successful]
    E -->|No| G[Show error message]
    G --> H[User retries]
    H --> D
    F --> I[Redirect to dashboard]
    I --> J([End])
    style A fill:#e1f5fe
    style J fill:#e1f5fe
    style E fill:#fff3e0
    style F fill:#e8f5e8
    style G fill:#ffebee"""
    elif any(word in topic.lower() for word in ['order', 'purchase', 'buy', 'shopping']):
        return """flowchart TD
    A([Start]) --> B[Customer browses products]
    B --> C[Customer selects items]
    C --> D[Customer adds to cart]
    D --> E[Customer proceeds to checkout]
    E --> F[Customer enters shipping details]
    F --> G[Customer enters payment info]
    G --> H{Payment successful?}
    H -->|Yes| I[Order confirmed]
    H -->|No| J[Show payment error]
    J --> K[Customer retries payment]
    K --> H
    I --> L[Send confirmation email]
    L --> M[Process order]
    M --> N([End])
    style A fill:#e1f5fe
    style N fill:#e1f5fe
    style H fill:#fff3e0
    style I fill:#e8f5e8
    style J fill:#ffebee"""
    elif any(word in topic.lower() for word in ['project', 'development', 'software', 'app']):
        return """flowchart TD
    A([Start]) --> B[Project Planning]
    B --> C[Requirements Gathering]
    C --> D[Design Phase]
    D --> E[Development]
    E --> F[Testing]
    F --> G{Tests Pass?}
    G -->|Yes| H[Deploy to Production]
    G -->|No| I[Bug Fixes]
    I --> E
    H --> J[Monitor & Maintain]
    J --> K([End])
    style A fill:#e1f5fe
    style K fill:#e1f5fe
    style G fill:#fff3e0
    style H fill:#e8f5e8
    style I fill:#ffebee"""
    elif any(word in topic.lower() for word in ['customer', 'support', 'help', 'service']):
        return """flowchart TD
    A([Start]) --> B[Customer contacts support]
    B --> C[Support agent receives request]
    C --> D[Agent categorizes issue]
    D --> E[Agent investigates problem]
    E --> F{Issue resolved?}
    F -->|Yes| G[Provide solution to customer]
    F -->|No| H[Escalate to specialist]
    H --> I[Specialist investigates]
    I --> J[Specialist provides solution]
    J --> G
    G --> K[Customer confirms resolution]
    K --> L[Close ticket]
    L --> M([End])
    style A fill:#e1f5fe
    style M fill:#e1f5fe
    style F fill:#fff3e0
    style G fill:#e8f5e8
    style H fill:#ffebee"""
    else:
        # Generic business process flowchart
        return """flowchart TD
    A([Start]) --> B[Initial Assessment]
    B --> C[Gather Information]
    C --> D[Analyze Requirements]
    D --> E[Plan Approach]
    E --> F[Execute Plan]
    F --> G{Success Criteria Met?}
    G -->|Yes| H[Complete Process]
    G -->|No| I[Review & Adjust]
    I --> J[Update Plan]
    J --> F
    H --> K[Document Results]
    K --> L[Review & Learn]
    L --> M([End])
    style A fill:#e1f5fe
    style M fill:#e1f5fe
    style G fill:#fff3e0
    style H fill:#e8f5e8
    style I fill:#ffebee"""
# ------------------ Figma API Wireframe Generator ------------------
def generate_mermaid_flowchart(title: str, description: str, file_content: str = None):
    gemini_prompt = (
        "You are an expert process analyst. Create a detailed and structured flowchart in Mermaid.js syntax. "
        "The flowchart MUST cover every step and decision described in the input, following a clear business logic and user flow.\n"
        "RULES:\n"
        "- The output must be ONLY the raw Mermaid code, without any introductory or concluding text.\n"
        "- Start with `flowchart TD` or `flowchart LR`.\n"
        "- Use a clear, complete, and logical flow.\n"
        "- Use `([Start])` for the beginning and `([End])` for the conclusion of the process.\n"
        "- Use `[Process Step]` for a general action or task.\n"
        "- Use `{Decision}` for a decision point (single curly braces, not double).\n"
        "- Every decision must have labeled edges (e.g., `Yes` and `No`).\n"
        "- Do not include any commentary outside the code.\n"
        "- Return ONLY the raw Mermaid code.\n"
        "- Ensure all node IDs are unique and simple (A, B, C, etc.).\n"
        "- Use proper Mermaid syntax without any special characters in node text.\n\n"
        "Process to be diagrammed:\n"
        f"Project Title: '{title}'\n"
        f"Description: '{description}'\n"
    )
    if file_content:
        gemini_prompt += f"Attached Document Content:\n{file_content}\n\n"
    gemini_prompt += "Generate the comprehensive Mermaid flowchart code based on the above requirements."
    raw = openai_generate(gemini_prompt, retries=3, model_name="gpt-5")
    mermaid_code = _extract_mermaid_only(raw)
    # Clean and validate the Mermaid code
    mermaid_code = _clean_mermaid_code(mermaid_code)
    ok, err = _basic_mermaid_validate(mermaid_code or "")
    if not ok:
        print(f"Mermaid validation failed: {err}. Using fallback.")
        mermaid_code = _fallback_mermaid(description or title)
    return mermaid_code.strip()
# ------------------ DB Setup ------------------
import sqlite3
def init_db():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        credits INTEGER DEFAULT 100,
        is_admin INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    # Check if columns exist and add them if they don't
    c.execute("PRAGMA table_info(users)")
    columns = [column[1] for column in c.fetchall()]
    if 'credits' not in columns:
        c.execute("ALTER TABLE users ADD COLUMN credits INTEGER DEFAULT 100")
    if 'is_admin' not in columns:
        c.execute("ALTER TABLE users ADD COLUMN is_admin INTEGER DEFAULT 0")
    if 'created_at' not in columns:
        c.execute("ALTER TABLE users ADD COLUMN created_at TIMESTAMP")
    # Update existing users to have 100 credits if they don't have any
    c.execute("UPDATE users SET credits = 100 WHERE credits IS NULL")
    conn.commit()
    conn.close()
init_db()
# ------------------ Generated Cache (DB-backed) ------------------
def _ensure_generated_cache_table():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute(
            '''CREATE TABLE IF NOT EXISTS generated_cache (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fingerprint TEXT UNIQUE NOT NULL,
                user_email TEXT,
                generation_type TEXT NOT NULL, -- Document | Flowchart | Wireframes
                title TEXT,
                description TEXT,
                extra TEXT, -- doc_type, filename, etc. JSON
                content TEXT, -- main payload: text/mermaid/json
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )'''
        )
        conn.commit()
    finally:
        conn.close()
def _compute_fingerprint(generation_type: str, title: str, description: str, extra: dict = None) -> str:
    import hashlib
    key = json.dumps({
        "type": generation_type or "",
        "title": (title or "").strip(),
        "description": (description or "").strip(),
        "extra": extra or {}
    }, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(key.encode('utf-8')).hexdigest()
def cache_get(fingerprint: str) -> Optional[dict]:
    _ensure_generated_cache_table()
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute("SELECT user_email, generation_type, title, description, extra, content, created_at FROM generated_cache WHERE fingerprint = ?", (fingerprint,))
        row = c.fetchone()
        if not row:
            return None
        user_email, generation_type, title, description, extra, content, created_at = row
        try:
            extra_json = json.loads(extra) if extra else {}
        except Exception:
            extra_json = {}
        return {
            "user_email": user_email,
            "generation_type": generation_type,
            "title": title,
            "description": description,
            "extra": extra_json,
            "content": content,
            "created_at": created_at
        }
    finally:
        conn.close()
def cache_put(fingerprint: str, user_email: str, generation_type: str, title: str, description: str, extra: dict, content: str):
    _ensure_generated_cache_table()
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute(
            "INSERT OR REPLACE INTO generated_cache (fingerprint, user_email, generation_type, title, description, extra, content) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (fingerprint, user_email, generation_type, title, description, json.dumps(extra or {}), content)
        )
        conn.commit()
    finally:
        conn.close()
def cache_get_latest_by_type_title(generation_type: str, title: str) -> Optional[dict]:
    """Return the most recent cache entry for a given type and title.
    Useful when you have manually edited DB content and want it served
    even if the exact fingerprint does not match the new request."""
    _ensure_generated_cache_table()
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute(
            """
            SELECT user_email, generation_type, title, description, extra, content, created_at
            FROM generated_cache
            WHERE generation_type = ? AND title = ?
            ORDER BY datetime(created_at) DESC
            LIMIT 1
            """,
            (generation_type, title)
        )
        row = c.fetchone()
        if not row:
            return None
        user_email, generation_type, title, description, extra, content, created_at = row
        try:
            extra_json = json.loads(extra) if extra else {}
        except Exception:
            extra_json = {}
        return {
            "user_email": user_email,
            "generation_type": generation_type,
            "title": title,
            "description": description,
            "extra": extra_json,
            "content": content,
            "created_at": created_at
        }
    finally:
        conn.close()


def cache_get_document_by_id(entry_id: int) -> Optional[dict]:
    """Fetch a Document-type cache entry by primary key ID."""
    _ensure_generated_cache_table()
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute(
            """
            SELECT title, extra, content, created_at
            FROM generated_cache
            WHERE id = ? AND generation_type = 'Document'
            LIMIT 1
            """,
            (entry_id,)
        )
        row = c.fetchone()
        if not row:
            return None
        title, extra, content, created_at = row
        try:
            extra_json = json.loads(extra) if extra else {}
        except Exception:
            extra_json = {}
        return {
            "title": title,
            "extra": extra_json,
            "content": content,
            "created_at": created_at,
        }
    finally:
        conn.close()
def cache_get_latest_document_by_title_and_type(title: str, doc_type: str) -> Optional[dict]:
    """Return latest Document cache entry for given title AND doc_type (from extra)."""
    _ensure_generated_cache_table()
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute(
            """
            SELECT user_email, generation_type, title, description, extra, content, created_at
            FROM generated_cache
            WHERE generation_type = 'Document' AND title = ?
            ORDER BY datetime(created_at) DESC
            LIMIT 20
            """,
            (title,)
        )
        rows = c.fetchall() or []
        for row in rows:
            user_email, generation_type, title_val, description, extra, content, created_at = row
            try:
                extra_json = json.loads(extra) if extra else {}
            except Exception:
                extra_json = {}
            if str(extra_json.get('doc_type', '')).strip().lower() == str(doc_type or '').strip().lower():
                return {
                    "user_email": user_email,
                    "generation_type": generation_type,
                    "title": title_val,
                    "description": description,
                    "extra": extra_json,
                    "content": content,
                    "created_at": created_at
                }
        return None
    finally:
        conn.close()
def get_all_document_titles():
    """Get all unique document titles from the database for fuzzy matching."""
    _ensure_generated_cache_table()
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute("SELECT DISTINCT title FROM generated_cache WHERE generation_type = 'Document' AND title IS NOT NULL")
        titles = [row[0] for row in c.fetchall() if row[0]]
        return titles
    finally:
        conn.close()
def get_user_by_email(email):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = c.fetchone()
    conn.close()
    return user
def add_user(email, password_hash):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users (email, password, credits) VALUES (?, ?, 100)", (email, password_hash))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()
def get_user_credits(email):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute("SELECT credits FROM users WHERE email = ?", (email,))
    result = c.fetchone()
    conn.close()
    return result[0] if result else 0
def deduct_credits(email, amount=10):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute("UPDATE users SET credits = credits - ? WHERE email = ? AND credits >= ?", (amount, email, amount))
        conn.commit()
        return c.rowcount > 0
    finally:
        conn.close()
def add_credits(email, amount):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute("UPDATE users SET credits = credits + ? WHERE email = ?", (amount, email))
        conn.commit()
        return c.rowcount > 0
    finally:
        conn.close()
def is_admin(email):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute("SELECT is_admin FROM users WHERE email = ?", (email,))
    result = c.fetchone()
    conn.close()
    return result[0] if result else 0
def get_all_users():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute("SELECT id, email, credits, is_admin, created_at FROM users ORDER BY created_at DESC")
    users = c.fetchall()
    conn.close()
    return users
def make_admin(email):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute("UPDATE users SET is_admin = 1 WHERE email = ?", (email,))
        conn.commit()
        return c.rowcount > 0
    finally:
        conn.close()
def delete_user(email):
    """Delete a user account"""
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute("DELETE FROM users WHERE email = ?", (email,))
        conn.commit()
        return c.rowcount > 0
    finally:
        conn.close()
def reduce_credits(email, amount):
    """Reduce credits from a user account"""
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute("UPDATE users SET credits = credits - ? WHERE email = ? AND credits >= ?", (amount, email, amount))
        conn.commit()
        return c.rowcount > 0
    finally:
        conn.close()
def update_session_credits():
    """Update session with current user credits"""
    if session.get('user_email'):
        session['user_credits'] = get_user_credits(session['user_email'])
def create_credit_request(user_email, requested_credits, payment_amount, payment_proof="", image_path=""):
    """Create a new credit request"""
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute("INSERT INTO credit_requests (user_email, requested_credits, payment_amount, payment_proof, image_path) VALUES (?, ?, ?, ?, ?)",
                 (user_email, requested_credits, payment_amount, payment_proof, image_path))
        conn.commit()
        return c.lastrowid
    finally:
        conn.close()
def get_credit_requests():
    """Get all credit requests for admin"""
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute("SELECT * FROM credit_requests ORDER BY created_at DESC")
        requests = c.fetchall()
        return requests
    finally:
        conn.close()
def approve_credit_request(request_id, approved_by):
    """Approve a credit request and add credits to user"""
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        # Get request details
        c.execute("SELECT user_email, requested_credits FROM credit_requests WHERE id = ?", (request_id,))
        request = c.fetchone()
   
        if request:
            user_email, credits = request[0], request[1]
       
            # Add credits to user
            c.execute("UPDATE users SET credits = credits + ? WHERE email = ?", (credits, user_email))
       
            # Update request status
            c.execute("UPDATE credit_requests SET status = 'approved', approved_at = CURRENT_TIMESTAMP, approved_by = ? WHERE id = ?",
                     (approved_by, request_id))
       
            conn.commit()
            return True
        return False
    finally:
        conn.close()
def reject_credit_request(request_id):
    """Reject a credit request"""
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute("UPDATE credit_requests SET status = 'rejected' WHERE id = ?", (request_id,))
        conn.commit()
        return c.rowcount > 0
    finally:
        conn.close()
def create_generation_history_table():
    """Create generation_history table if it doesn't exist"""
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute('''CREATE TABLE IF NOT EXISTS generation_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT NOT NULL,
            generation_type TEXT NOT NULL,
            title TEXT,
            credits_used INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        conn.commit()
    finally:
        conn.close()
def log_generation(user_email, generation_type, title, credits_used):
    """Log a generation activity and clean up old entries"""
    create_generation_history_table()
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute("INSERT INTO generation_history (user_email, generation_type, title, credits_used) VALUES (?, ?, ?, ?)",
                 (user_email, generation_type, title, credits_used))
        conn.commit()
   
        # Clean up old history entries (keep only 10 most recent)
        cleanup_old_generation_history(user_email)
    finally:
        conn.close()
def get_user_generation_history(user_email):
    """Get user's generation history (limited to 10 entries)"""
    create_generation_history_table()
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute("SELECT * FROM generation_history WHERE user_email = ? ORDER BY created_at DESC LIMIT 10", (user_email,))
        history = c.fetchall()
        return history
    finally:
        conn.close()
def clear_user_generation_history(user_email):
    """Clear all generation history for a user"""
    create_generation_history_table()
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute("DELETE FROM generation_history WHERE user_email = ?", (user_email,))
        conn.commit()
        return c.rowcount
    finally:
        conn.close()
def cleanup_old_generation_history(user_email):
    """Keep only the 10 most recent entries and delete the rest"""
    create_generation_history_table()
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        # Get the IDs of the 10 most recent entries
        c.execute("""
            SELECT id FROM generation_history
            WHERE user_email = ?
            ORDER BY created_at DESC
            LIMIT 10
        """, (user_email,))
        recent_ids = [row[0] for row in c.fetchall()]
   
        if recent_ids:
            # Delete all entries except the 10 most recent
            placeholders = ','.join(['?' for _ in recent_ids])
            c.execute(f"""
                DELETE FROM generation_history
                WHERE user_email = ? AND id NOT IN ({placeholders})
            """, [user_email] + recent_ids)
            deleted_count = c.rowcount
        else:
            deleted_count = 0
       
        conn.commit()
        return deleted_count
    finally:
        conn.close()
def get_user_stats(user_email):
    """Get user statistics"""
    create_generation_history_table()
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        # Total generations
        c.execute("SELECT COUNT(*) FROM generation_history WHERE user_email = ?", (user_email,))
        total_generations = c.fetchone()[0]
   
        # Total credits used
        c.execute("SELECT SUM(credits_used) FROM generation_history WHERE user_email = ?", (user_email,))
        total_credits_used = c.fetchone()[0] or 0
   
        # Current credits
        current_credits = get_user_credits(user_email)
   
        return {
            'total_generations': total_generations,
            'total_credits_used': total_credits_used,
            'current_credits': current_credits
        }
    finally:
        conn.close()
def _parse_json_from_text(text: str) -> Optional[dict]:
    try:
        m = re.search(r"\{[\s\S]*\}", text)
        if not m:
            return None
        return json.loads(m.group(0))
    except Exception:
        return None
def get_website_pages_from_openai(title: str, description: str):
    """
    Get a list of main static pages for the website from OpenAI.
    Returns a list of page names that will be used for wireframe generation.
    """
    # Curated pages for known travel/airline brands
    tl = (title or "").strip().lower()
    if any(k in tl for k in ["indigo", "indi go", "6e"]):
        return [
            "Home",
            "Book a Flight",
            "Web Check-in",
            "Manage Booking",
            "Flight Status",
            "Offers",
            "Baggage Information",
            "Support"
        ]
    if any(k in tl for k in ["makemytrip", "make my trip", "mmt"]):
        return [
            "Home",
            "Flights",
            "Hotels",
            "Trains",
            "Buses",
            "Cabs",
            "Holidays",
            "Forex"
        ]
    pages_prompt = f"""
    Give me a list of the general/static pages available on the official "{title}" website (like Home, Account, Help Center, FAQ, Media Center, Investor Relations, Terms of Use, Privacy Policy, movies, player, etc.).
    Context: {description if description else "General website"}
    Don't include dynamic or endless content pages such as TV shows, or genre-specific listings. I only want the main fixed site pages that usually appear in the navigation or footer.
    Return ONLY a simple list of page names, one per line, without numbers or bullets. For example:
    Home
    About
    Contact
    Services
    """
    try:
        response = openai_generate(pages_prompt, retries=2)
        if response and not response.startswith("[ERROR]"):
            # Parse the response to extract page names
            pages = []
            for line in response.strip().split('\n'):
                page = line.strip()
                if page and not page.startswith('#') and not page.startswith('-') and not page.startswith('*'):
                    # Clean up the page name
                    page = page.replace('•', '').replace('-', '').replace('*', '').strip()
                    if page and len(page) > 1:
                        # Limit to reasonable number of pages (max 8)
                        pages.append(page)
       
            # Ensure we have at least some basic pages
            if not pages:
                pages = ["Home", "About", "Contact", "Services"]
       
            # Limit to reasonable number of pages (max 8)
            return pages[:8]
    except Exception as e:
        print(f"OpenAI pages generation failed: {e}")
    # Fallback pages if OpenAI fails
    return ["Home", "About", "Contact", "Services", "Help", "Privacy", "Terms"]
def detect_website_type_with_openai(title: str, description: str, node_label: str) -> str:
    """
    Use OpenAI to intelligently detect website type based on title, description, and node label.
    Returns the most appropriate website type for unique wireframe generation.
    """
    # Create a comprehensive prompt for OpenAI to analyze and determine website type
    analysis_prompt = f"""
    Analyze the following website information and determine the most appropriate website type:
    Title: "{title}"
    Description: "{description}"
    Node Label: "{node_label}"
    Based on this information, classify this website into ONE of these categories:
    - ecommerce (online shopping, marketplace, retail)
    - social (social media, community, networking)
    - tech (developer tools, programming, software)
    - streaming (video/music streaming, entertainment)
    - blog (content, articles, news)
    - dashboard (admin panel, analytics, management)
    - portfolio (creative showcase, personal work)
    - banking (financial services, banking)
    - education (learning, courses, training)
    - business (corporate, services, professional)
    - healthcare (medical, health services)
    - travel (booking, tourism, hospitality)
    - news (journalism, media, press)
    - gaming (games, gaming platform)
    Return ONLY the category name (e.g., "ecommerce" or "social"). No explanations.
    """
    try:
        response = openai_generate(analysis_prompt, retries=2)
        if response and not response.startswith("[ERROR]"):
            # Clean the response and validate
            detected_type = response.strip().lower()
            valid_types = ['ecommerce', 'social', 'tech', 'streaming', 'blog', 'dashboard',
                          'portfolio', 'banking', 'education', 'business', 'healthcare',
                          'travel', 'news', 'gaming']
       
            if detected_type in valid_types:
                return detected_type
    except Exception as e:
        print(f"OpenAI website type detection failed: {e}")
    # Fallback: Use keyword-based detection if OpenAI fails
    text = f"{title} {description} {node_label}".lower()
    # Airline brand shortcuts
    if any(k in text for k in ["indigo", "indi go", "air india", "vistara", "spicejet", "go first", "akasa", "airasia", "air asia"]):
        return 'travel'
    # E-commerce keywords
    if any(word in text for word in ['shop', 'store', 'buy', 'sell', 'product', 'cart', 'order', 'payment', 'ecommerce', 'amazon', 'flipkart', 'marketplace', 'retail']):
        return 'ecommerce'
    # Social media keywords
    elif any(word in text for word in ['social', 'facebook', 'twitter', 'instagram', 'linkedin', 'chat', 'message', 'post', 'feed', 'friend', 'profile', 'community']):
        return 'social'
    # Tech/Developer keywords
    elif any(word in text for word in ['github', 'git', 'code', 'developer', 'programming', 'software', 'tech', 'api', 'repository', 'commit', 'pull request', 'coding']):
        return 'tech'
    # Streaming/Entertainment keywords
    elif any(word in text for word in ['streaming', 'netflix', 'youtube', 'video', 'movie', 'entertainment', 'media', 'watch', 'play', 'music', 'audio']):
        return 'streaming'
    # Blog/Content keywords
    elif any(word in text for word in ['blog', 'article', 'news', 'content', 'writing', 'publish', 'post', 'journal', 'magazine']):
        return 'blog'
    # Dashboard/Admin keywords
    elif any(word in text for word in ['dashboard', 'admin', 'analytics', 'report', 'data', 'chart', 'statistics', 'management', 'control panel']):
        return 'dashboard'
    # Portfolio keywords
    elif any(word in text for word in ['portfolio', 'gallery', 'work', 'project', 'creative', 'design', 'art', 'showcase']):
        return 'portfolio'
    # Banking/Finance keywords
    elif any(word in text for word in ['bank', 'banking', 'finance', 'money', 'account', 'payment', 'transaction', 'credit', 'loan', 'investment']):
        return 'banking'
    # Education keywords
    elif any(word in text for word in ['education', 'course', 'learn', 'student', 'teacher', 'school', 'university', 'training', 'tutorial', 'academy']):
        return 'education'
    # Business keywords
    elif any(word in text for word in ['business', 'company', 'corporate', 'service', 'consulting', 'enterprise', 'professional']):
        return 'business'
    # Healthcare keywords
    elif any(word in text for word in ['health', 'medical', 'doctor', 'hospital', 'clinic', 'patient', 'healthcare', 'medicine']):
        return 'healthcare'
    # Travel keywords
    elif any(word in text for word in ['travel', 'hotel', 'booking', 'flight', 'vacation', 'tourism', 'trip', 'reservation']):
        return 'travel'
    # News keywords
    elif any(word in text for word in ['news', 'article', 'journalism', 'media', 'press', 'breaking', 'headlines', 'reporter']):
        return 'news'
    # Gaming keywords
    elif any(word in text for word in ['game', 'gaming', 'player', 'score', 'level', 'quest', 'tournament', 'esports']):
        return 'gaming'
    # If nothing matches, return 'business' as a sensible default
    else:
        return 'business'
def _get_wireframe_spec_from_openai(node_label: str, title: str = "", description: str = "", website_pages: list = None) -> dict:
    """
    Enhanced wireframe spec generation that considers website type for unique layouts.
    """
    website_type = detect_website_type_with_openai(title, description, node_label)
    # Dynamic prompt generation based on website type and context
    base_prompt = f"Design a {website_type} website layout for '{node_label}'"
    if title:
        base_prompt += f" titled '{title}'"
    if description:
        base_prompt += f". Context: {description}"
    # Add website pages information if available
    if website_pages and len(website_pages) > 0:
        pages_text = ", ".join(website_pages)
        base_prompt += f". Available pages: {pages_text}"
    type_specific_requirements = {
        'ecommerce': "Include product search, categories, shopping cart, user account, and product grid. Focus on conversion optimization.",
        'social': "Include user feed, navigation, profile section, messaging, and social interactions.",
        'tech': "Include code repositories, documentation, collaboration tools, and technical features.",
        'streaming': "Include video player, content recommendations, user profiles, and media browsing.",
        'blog': "Include article listings, categories, author info, and content navigation.",
        'dashboard': "Include analytics, data visualization, management tools, and reporting features.",
        'portfolio': "Include project gallery, about section, contact info, and creative showcase.",
        'banking': "Include account info, transactions, security features, and financial tools.",
        'education': "Include course listings, learning progress, student tools, and educational content.",
        'business': "Include services, company info, contact forms, and professional presentation.",
        'healthcare': "Include patient portal, appointment booking, medical information, and health services.",
        'travel': "Include booking system, destination info, travel packages, and customer reviews.",
        'news': "Include article listings, breaking news, categories, and reader engagement features.",
        'gaming': "Include game library, player profiles, leaderboards, and community features."
    }
    final_prompt = f"{base_prompt}. {type_specific_requirements.get(website_type, 'Include standard navigation, content areas, and common web elements.')}"
    prompt = (
        f"{final_prompt}\n\n"
        "Return ONLY compact JSON with keys: title, hasSidebar (bool), hasTopNav (bool), cardRows (2-4), cardCols (1-3), buttons (1-6), showBreadcrumb (bool), showFooter (bool), showSearch (bool), websiteType (string).\n"
        "Example:\n"
        '{"title":"Home","hasSidebar":true,"hasTopNav":true,"cardRows":3,"cardCols":2,"buttons":3,"showBreadcrumb":true,"showFooter":true,"showSearch":true,"websiteType":"ecommerce"}'
    )
    resp = openai_generate(prompt, retries=2)
    spec = _parse_json_from_text(resp) or {}
    # Enhanced defaults based on website type
    type_defaults = {
        'ecommerce': {"hasSidebar": True, "cardRows": 3, "cardCols": 3, "buttons": 4, "showSearch": True},
        'social': {"hasSidebar": True, "cardRows": 4, "cardCols": 1, "buttons": 2, "showSearch": True},
        'tech': {"hasSidebar": True, "cardRows": 2, "cardCols": 2, "buttons": 3, "showSearch": True},
        'streaming': {"hasSidebar": False, "cardRows": 2, "cardCols": 4, "buttons": 2, "showSearch": True},
        'blog': {"hasSidebar": True, "cardRows": 4, "cardCols": 1, "buttons": 2, "showSearch": False},
        'dashboard': {"hasSidebar": True, "cardRows": 3, "cardCols": 2, "buttons": 5, "showSearch": False},
        'portfolio': {"hasSidebar": False, "cardRows": 3, "cardCols": 3, "buttons": 3, "showSearch": False},
        'banking': {"hasSidebar": True, "cardRows": 2, "cardCols": 2, "buttons": 4, "showSearch": False},
        'education': {"hasSidebar": True, "cardRows": 3, "cardCols": 2, "buttons": 3, "showSearch": True},
        'business': {"hasSidebar": False, "cardRows": 2, "cardCols": 3, "buttons": 3, "showSearch": False},
        'healthcare': {"hasSidebar": True, "cardRows": 2, "cardCols": 2, "buttons": 4, "showSearch": True},
        'travel': {"hasSidebar": True, "cardRows": 3, "cardCols": 2, "buttons": 3, "showSearch": True},
        'news': {"hasSidebar": True, "cardRows": 4, "cardCols": 1, "buttons": 2, "showSearch": True},
        'gaming': {"hasSidebar": True, "cardRows": 3, "cardCols": 3, "buttons": 4, "showSearch": True}
    }
    # Use business as fallback instead of generic
    defaults = type_defaults.get(website_type, type_defaults['business'])
    return {
        "title": spec.get("title") or node_label,
        "hasSidebar": bool(spec.get("hasSidebar", defaults["hasSidebar"])),
        "hasTopNav": bool(spec.get("hasTopNav", True)),
        "cardRows": max(2, min(4, int(spec.get("cardRows", defaults["cardRows"]) or defaults["cardRows"]))),
        "cardCols": max(1, min(3, int(spec.get("cardCols", defaults["cardCols"]) or defaults["cardCols"]))),
        "buttons": max(1, min(6, int(spec.get("buttons", defaults["buttons"]) or defaults["buttons"]))),
        "showBreadcrumb": bool(spec.get("showBreadcrumb", True)),
        "showFooter": bool(spec.get("showFooter", True)),
        "showSearch": bool(spec.get("showSearch", defaults["showSearch"])),
        "websiteType": spec.get("websiteType") or website_type,
    }
def _generate_wireframe_svg(spec: dict, out_path: str, website_pages: list = None, page_title: str = None):
    out_path = out_path.replace('.png', '.svg') # Ensure SVG extension
    # Build detailed prompt for OpenAI to generate SVG
    prompt = f"""
    Generate a detailed SVG code for a website wireframe mockup.
    Website type: {spec['websiteType']}
    Page title: {page_title or spec['title']}
    Description: Create a full-page wireframe with:
    - Header/top nav: {'yes' if spec['hasTopNav'] else 'no'}
    - Sidebar: {'left sidebar' if spec['hasSidebar'] else 'no sidebar'}
    - Search bar: {'yes' if spec['showSearch'] else 'no'}
    - Breadcrumb: {'yes' if spec['showBreadcrumb'] else 'no'}
    - Footer: {'yes' if spec['showFooter'] else 'no'}
    - Main content: grid with {spec['cardRows']} rows x {spec['cardCols']} columns of placeholder cards
    - Buttons: {spec['buttons']} action buttons
    """
    if website_pages:
        prompt += f"Navigation links: {', '.join(website_pages)}\n"
    prompt += """
    Use <rect> for boxes, <text> for labels, <line> for lines.
    Make it 1024x1024 viewBox.
    Include styles for colors, use simple gray tones.
    Output ONLY the raw SVG code, no explanations, no ```.
    Start with <svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024"> and end with </svg>.
    Make the layout realistic and professional.
    """
    # Generate SVG code using OpenAI
    raw_svg = openai_generate(prompt, retries=3)
    # Extract clean SVG
    svg_match = re.search(r'<svg[\s\S]*?</svg>', raw_svg, re.DOTALL | re.IGNORECASE)
    if svg_match:
        svg_code = svg_match.group(0)
    else:
        # Fallback simple SVG
        svg_code = '''
        <svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">
            <rect x="0" y="0" width="1024" height="1024" fill="#f0f0f0"/>
            <text x="512" y="512" font-size="40" text-anchor="middle" fill="#333">Wireframe for {page_title}</text>
        </svg>
        '''.format(page_title=page_title or spec['title'])
    # Save to file
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(svg_code)
def generate_wireframes_for_nodes(nodes, filename, title="", description=""):
    """
    Flowchart ke har node ka wireframe generate karta hai using enhanced AI with website type detection.
    Images ko static/wireframes/<filename>/ folder me save karta hai.
    Returns a list of URL paths for the generated images.
    """
    # Sanitize folder name to prevent OS path issues
    safe_folder_name = secure_filename(filename) or "wireframe"
    wireframe_folder = os.path.join('static', 'wireframes', safe_folder_name)
    os.makedirs(wireframe_folder, exist_ok=True)
    generated_paths = []
    # Get website pages from OpenAI first
    website_pages = []
    if title:
        print(f"[🔍] Getting website pages for '{title}' from OpenAI...")
        website_pages = get_website_pages_from_openai(title, description)
        print(f"[📄] Generated pages: {', '.join(website_pages)}")
    for node in nodes:
        try:
            # Pass title, description, and website pages for better wireframe generation
            spec = _get_wireframe_spec_from_openai(node, title, description, website_pages)
            safe_node_name = secure_filename(node)
            img_path = os.path.join(wireframe_folder, f"{safe_node_name}.svg")
            _generate_wireframe_svg(spec, img_path, website_pages, page_title=node)
            url_path_for_template = os.path.join('wireframes', safe_folder_name, f"{safe_node_name}.svg").replace('\\', '/')
            generated_paths.append(url_for('static', filename=url_path_for_template))
            print(f"[✔] Wireframe generated for node: {node} (Type: {spec.get('websiteType', 'business')})")
        except Exception as e:
            print(f"[❌] Failed to generate wireframe for node: {node} -> {str(e)}")
    return generated_paths
# ------------------ Auth Routes ------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if session.get('logged_in'):
        return redirect(url_for('index'))
    error = None
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = get_user_by_email(email)
        if user and check_password_hash(user[2], password):
            session['logged_in'] = True
            session['user_email'] = email
            session['user_credits'] = get_user_credits(email)
            return redirect(url_for('index'))
        # Temporary bypass for testing
        elif email == 'test@example.com' and password == 'test123':
            session['logged_in'] = True
            session['user_email'] = email
            session['user_credits'] = get_user_credits(email)
            return redirect(url_for('index'))
        else:
            error = "Invalid credentials!"
    return render_template('login.html', error=error)
@app.route('/register', methods=['GET', 'POST'])
def register():
    if session.get('logged_in'):
        return redirect(url_for('home'))
    error, success = None, None
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        if not email or not password:
            error = "Please provide both email and password."
        elif get_user_by_email(email):
            error = "Email is already registered."
        else:
            password_hash = generate_password_hash(password)
            if add_user(email, password_hash):
                success = "Registration successful! Please log in."
            else:
                error = "Error occurred. Try again."
    return render_template('register.html', error=error, success=success)
@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if session.get('logged_in'):
        return redirect(url_for('index'))
    error = None
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = get_user_by_email(email)
        if user and check_password_hash(user[2], password):
            # Check if user is admin
            if is_admin(email):
                session['logged_in'] = True
                session['user_email'] = email
                session['user_credits'] = get_user_credits(email)
                session['is_admin'] = True
                return redirect(url_for('admin_dashboard'))
            else:
                error = "Access denied. Admin privileges required."
        else:
            error = "Invalid admin credentials!"
    return render_template('admin_login.html', error=error)
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))
@app.route('/home')
def home():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    user_email = session.get('user_email')
    user_credits = get_user_credits(user_email)
    is_admin_user = is_admin(user_email)
    return render_template("home.html", credits=user_credits, is_admin=is_admin_user)
# ------------------ Admin Routes ------------------
@app.route('/admin')
def admin_dashboard():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    user_email = session.get('user_email')
    if not is_admin(user_email):
        return "Access denied. Admin privileges required.", 403
    users = get_all_users()
    return render_template('admin_dashboard.html', users=users)
@app.route('/admin/add_credits', methods=['POST'])
def admin_add_credits():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    user_email = session.get('user_email')
    if not is_admin(user_email):
        return "Access denied. Admin privileges required.", 403
    target_email = request.form.get('email')
    credits_to_add = int(request.form.get('credits', 0))
    if add_credits(target_email, credits_to_add):
        # If admin is adding credits to their own account, update session
        if target_email == user_email:
            update_session_credits()
        return redirect(url_for('admin_dashboard'))
    else:
        return "Failed to add credits", 400
@app.route('/admin/make_admin', methods=['POST'])
def admin_make_admin():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    user_email = session.get('user_email')
    if not is_admin(user_email):
        return "Access denied. Admin privileges required.", 403
    target_email = request.form.get('email')
    if make_admin(target_email):
        return redirect(url_for('admin_dashboard'))
    else:
        return "Failed to make admin", 400
@app.route('/admin/delete_user', methods=['POST'])
def admin_delete_user():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    user_email = session.get('user_email')
    if not is_admin(user_email):
        return "Access denied. Admin privileges required.", 403
    target_email = request.form.get('email')
    # Prevent admin from deleting themselves
    if target_email == user_email:
        return "Cannot delete your own account", 400
    if delete_user(target_email):
        return redirect(url_for('admin_dashboard'))
    else:
        return "Failed to delete user", 400
@app.route('/admin/reduce_credits', methods=['POST'])
def admin_reduce_credits():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    user_email = session.get('user_email')
    if not is_admin(user_email):
        return "Access denied. Admin privileges required.", 403
    target_email = request.form.get('email')
    credits_to_reduce = int(request.form.get('credits', 0))
    if credits_to_reduce <= 0:
        return "Invalid credit amount", 400
    if reduce_credits(target_email, credits_to_reduce):
        # If admin is reducing credits from their own account, update session
        if target_email == user_email:
            update_session_credits()
        return redirect(url_for('admin_dashboard'))
    else:
        return "Failed to reduce credits (user may not have enough credits)", 400
# ------------------ Credit Request Routes ------------------
@app.route('/request_credits', methods=['GET', 'POST'])
def request_credits():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    if request.method == 'POST':
        user_email = session.get('user_email')
        requested_credits = int(request.form.get('credits', 0))
        payment_amount = float(request.form.get('amount', 0))
        payment_proof = request.form.get('payment_proof', '')
   
        # Handle file upload
        image_path = ""
        if 'payment_image' in request.files:
            file = request.files['payment_image']
            if file and file.filename:
                # Validate file type
                allowed_extensions = {'png', 'jpg', 'jpeg'}
                if '.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in allowed_extensions:
                    # Generate unique filename
                    import uuid
                    filename = f"{uuid.uuid4()}_{file.filename}"
                    file_path = f"uploads/payment_proofs/{filename}"
               
                    # Create directory if it doesn't exist
                    import os
                    os.makedirs("uploads/payment_proofs", exist_ok=True)
               
                    # Save file
                    file.save(file_path)
                    image_path = file_path
                else:
                    return render_template('request_credits.html', error="Invalid file type. Please upload PNG, JPG, or JPEG images only.")
   
        if requested_credits > 0 and payment_amount > 0:
            create_credit_request(user_email, requested_credits, payment_amount, payment_proof, image_path)
            return render_template('request_credits.html', success="Credit request submitted successfully! Admin will review and approve after payment verification.")
        else:
            return render_template('request_credits.html', error="Please enter valid credits and payment amount.")
    return render_template('request_credits.html')
@app.route('/admin/credit_requests')
def admin_credit_requests():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    user_email = session.get('user_email')
    if not is_admin(user_email):
        return "Access denied. Admin privileges required.", 403
    requests = get_credit_requests()
    return render_template('admin_credit_requests.html', requests=requests)
@app.route('/admin/approve_request', methods=['POST'])
def admin_approve_request():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    user_email = session.get('user_email')
    if not is_admin(user_email):
        return "Access denied. Admin privileges required.", 403
    request_id = int(request.form.get('request_id'))
    if approve_credit_request(request_id, user_email):
        # Update session credits for the user whose request was approved
        update_session_credits()
        return redirect(url_for('admin_credit_requests'))
    else:
        return "Failed to approve request", 400
@app.route('/admin/reject_request', methods=['POST'])
def admin_reject_request():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    user_email = session.get('user_email')
    if not is_admin(user_email):
        return "Access denied. Admin privileges required.", 403
    request_id = int(request.form.get('request_id'))
    if reject_credit_request(request_id):
        return redirect(url_for('admin_credit_requests'))
    else:
        return "Failed to reject request", 400
# ------------------ User Profile Routes ------------------
@app.route('/profile')
def user_profile():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    user_email = session.get('user_email')
    # Get user stats and history
    stats = get_user_stats(user_email)
    history = get_user_generation_history(user_email)
    return render_template('user_profile.html',
                         stats=stats,
                         history=history,
                         user_email=user_email)
@app.route('/clear_history', methods=['POST'])
def clear_history():
    """Clear user's generation history"""
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    user_email = session.get('user_email')
    deleted_count = clear_user_generation_history(user_email)
    return redirect(url_for('user_profile'))
def generate_title_summary(content: str, doc_type: str) -> tuple[str, str]:
    """
    Use OpenAI to generate a short title and summary from document content.
    """
    if not content or len(content.strip()) < 10:
        return "Untitled Document", "No description available from content."
    prompt = f"""
    Analyze this document content and generate:
    1. A short, professional title (3-6 words) based on the main topic.
    2. A 1-2 sentence summary of the key points.
    Topic: {doc_type or 'General Document'}
    Content: {content[:2000]} # Truncate for prompt length
    Respond ONLY in this exact format (no extra text):
    Title: [Your Title Here]
    Summary: [1-2 sentences here]
    """
    response = openai_generate(prompt, retries=2, model_name="gpt-5")
    # Parse response
    title_match = re.search(r'Title:\s*(.+)', response, re.IGNORECASE)
    summary_match = re.search(r'Summary:\s*(.+)', response, re.IGNORECASE | re.DOTALL)
    title = title_match.group(1).strip() if title_match else "Untitled Document"
    summary = summary_match.group(1).strip() if summary_match else "Summary could not be generated."
    # Clean up
    title = re.sub(r'[^\w\s\-]', '', title).strip() # Remove special chars
    title = ' '.join(title.split()) # Normalize spaces
    return title, summary
# ------------------ Document Generation ------------------
def init_documents_table():
    """Create the documents table if it doesn't exist."""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        # Create table if not exists
        c.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                type TEXT NOT NULL,
                user_email TEXT NOT NULL,
                content TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        conn.close()
        print("[INFO] Documents table initialized or already exists.")
    except Exception as e:
        print(f"[ERROR] Initializing documents table: {e}")
       
def migrate_cache_to_documents(user_email):
    """Migrate existing documents from generated_cache to documents table if not already migrated."""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
       
        # Get all Document type entries from cache
        c.execute("""
            SELECT title, content, created_at, extra
            FROM generated_cache
            WHERE user_email = ?
            AND generation_type = 'Document'
        """, (user_email,))
        rows = c.fetchall()
       
        migrated = 0
        for title, content, created_at, extra_json in rows:
            try:
                import json
                extra = json.loads(extra_json) if extra_json else {}
                doc_type = extra.get('doc_type', 'DEFAULT')
               
                # Only migrate BRD, Project Overview, SRS, FRS types
                if doc_type in ['BRD', 'Project Overview', 'SRS', 'FRS']:
                    # Check if already exists
                    c.execute("""
                        SELECT id FROM documents
                        WHERE title = ? AND user_email = ? AND type = ?
                    """, (title or "Untitled Document", user_email, doc_type))
                    exists = c.fetchone()
                   
                    if not exists:
                        c.execute("""
                            INSERT INTO documents (title, type, user_email, content, timestamp)
                            VALUES (?, ?, ?, ?, ?)
                        """, (title or "Untitled Document", doc_type, user_email, content or "", created_at))
                        migrated += 1
            except Exception as e:
                print(f"[WARNING] Failed to migrate document '{title}': {e}")
       
        conn.commit()
        conn.close()
        if migrated > 0:
            print(f"[INFO] Migrated {migrated} documents from cache to documents table for {user_email}")
    except Exception as e:
        print(f"[ERROR] Migrating cache to documents: {e}")
        import traceback
        traceback.print_exc()
def fetch_available_docs(user_email):
    """Fetch user's available documents from admin DB (generated_cache), grouped by type.
    Only documents present in generated_cache (generation_type='Document') are returned.
    """
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute(
            """
            SELECT title, extra FROM generated_cache
            WHERE user_email = ? AND generation_type = 'Document'
            ORDER BY created_at DESC
            """,
            (user_email,),
        )
        rows = c.fetchall()
        conn.close()
        available_docs = {t: [] for t in ['BRD', 'Project Overview', 'SRS', 'FRS']}
        for title, extra in rows:
            try:
                extra_json = json.loads(extra) if extra else {}
            except Exception:
                extra_json = {}
            doc_type = extra_json.get('doc_type') or 'DEFAULT'
            if doc_type in available_docs:
                available_docs[doc_type].append(title)
        print(f"[DEBUG] Available docs (admin/gcache) for {user_email}: {available_docs}")
        return available_docs
    except Exception as e:
        print(f"[ERROR] Fetching available docs from cache: {e}")
        import traceback
        traceback.print_exc()
        return {t: [] for t in ['BRD', 'Project Overview', 'SRS', 'FRS']}
@app.route('/api/available_documents', methods=['GET'])
def api_available_documents():
    """API endpoint to fetch available documents by type for the current user."""
    if not session.get('logged_in'):
        return jsonify({'error': 'Unauthorized'}), 401
   
    user_email = session.get('user_email')
    doc_type = request.args.get('doc_type', '').strip()
   
    print(f"[DEBUG] API request - user: {user_email}, doc_type: '{doc_type}'")
   
    if not doc_type:
        return jsonify({'error': 'doc_type parameter is required'}), 400
   
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        # Read from admin DB (generated_cache) only
        c.execute(
            """
            SELECT id, title, created_at, extra FROM generated_cache
            WHERE user_email = ? AND generation_type = 'Document'
            ORDER BY created_at DESC
            """,
            (user_email,),
        )
        rows = c.fetchall()
        conn.close()
        documents = []
        for doc_id, title, created_at, extra in rows:
            try:
                extra_json = json.loads(extra) if extra else {}
            except Exception:
                extra_json = {}
            d_type = extra_json.get('doc_type')
            # Only include requested type
            if d_type == doc_type:
                documents.append({
                    'id': doc_id,
                    'title': title,
                    'type': d_type,
                    'created_at': created_at,
                })
        print(f"[DEBUG] Found {len(documents)} documents of type '{doc_type}' in admin DB for {user_email}")
        return jsonify(documents)
    except Exception as e:
        print(f"[ERROR] API fetching available docs: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': 'Internal server error'}), 500


@app.route('/api/documents/<int:doc_id>/rename', methods=['POST'])
def api_rename_document(doc_id: int):
    """Rename a cached/generated document for the current user."""
    if not session.get('logged_in'):
        return jsonify({'error': 'Unauthorized'}), 401

    payload = request.get_json(silent=True) or {}
    new_title = (payload.get('new_title') or '').strip()

    if not new_title:
        return jsonify({'error': 'new_title is required'}), 400

    if len(new_title) > 255:
        return jsonify({'error': 'new_title is too long'}), 400

    user_email = session.get('user_email')

    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        c.execute(
            """
            SELECT title, extra
            FROM generated_cache
            WHERE id = ? AND user_email = ? AND generation_type = 'Document'
            LIMIT 1
            """,
            (doc_id, user_email),
        )
        row = c.fetchone()
        if not row:
            return jsonify({'error': 'Document not found'}), 404

        old_title, extra = row
        try:
            extra_json = json.loads(extra) if extra else {}
        except Exception:
            extra_json = {}
        doc_type = extra_json.get('doc_type')

        c.execute(
            """
            UPDATE generated_cache
            SET title = ?
            WHERE id = ? AND user_email = ? AND generation_type = 'Document'
            """,
            (new_title, doc_id, user_email),
        )
        updated_rows = c.rowcount

        linked_doc_id = None
        if doc_type:
            c.execute(
                """
                SELECT id
                FROM documents
                WHERE user_email = ? AND type = ? AND title = ?
                ORDER BY datetime(timestamp) DESC
                LIMIT 1
                """,
                (user_email, doc_type, old_title or ''),
            )
            doc_row = c.fetchone()
            if doc_row:
                linked_doc_id = doc_row[0]
                c.execute(
                    """
                    UPDATE documents
                    SET title = ?
                    WHERE id = ?
                    """,
                    (new_title, linked_doc_id),
                )

        conn.commit()
        return jsonify({
            'success': True,
            'updated_cache': updated_rows > 0,
            'updated_document_id': linked_doc_id,
            'new_title': new_title,
            'old_title': old_title,
            'doc_type': doc_type,
        })
    except Exception as e:
        conn.rollback()
        print(f"[ERROR] Renaming document id={doc_id}: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': 'Internal server error'}), 500
    finally:
        conn.close()


@app.route('/api/documents/delete', methods=['POST'])
def api_delete_document():
    """Delete a document for the current user by title (and optional type)."""
    if not session.get('logged_in'):
        return jsonify({'error': 'Unauthorized'}), 401
    user_email = session.get('user_email')
    data = request.get_json(silent=True) or {}
    title = (data.get('title') or '').strip()
    doc_type = (data.get('type') or '').strip() or None
    if not title:
        return jsonify({'error': 'title is required'}), 400
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        if doc_type:
            c.execute(
                """
                DELETE FROM documents
                WHERE user_email = ? AND title = ? AND type = ?
                """,
                (user_email, title, doc_type),
            )
        else:
            c.execute(
                """
                DELETE FROM documents
                WHERE user_email = ? AND title = ?
                """,
                (user_email, title),
            )
        deleted = c.rowcount
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'deleted': deleted})
    except Exception as e:
        print(f"[ERROR] Deleting document: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': 'Internal server error'}), 500
@app.route('/api/available_flowcharts', methods=['GET'])
def api_available_flowcharts():
    """API endpoint to fetch available flowcharts for the current user."""
    if not session.get('logged_in'):
        return jsonify({'error': 'Unauthorized'}), 401
   
    user_email = session.get('user_email')
   
    print(f"[DEBUG] API request for flowcharts - user: {user_email}")
   
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        # Fetch flowcharts from generated_cache table
        c.execute("""
            SELECT id, title, created_at FROM generated_cache
            WHERE user_email = ? AND generation_type = 'Flowchart'
            ORDER BY created_at DESC
        """, (user_email,))
        rows = c.fetchall()
        conn.close()
       
        print(f"[DEBUG] Found {len(rows)} flowcharts for {user_email}")
       
        flowcharts = []
        for fc_id, title, created_at in rows:
            flowcharts.append({
                'id': fc_id,
                'title': title or "Untitled Flowchart",
                'created_at': created_at
            })
       
        return jsonify(flowcharts)
    except Exception as e:
        print(f"[ERROR] API fetching available flowcharts: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': 'Internal server error'}), 500
@app.route('/api/flowcharts/delete', methods=['POST'])
def api_delete_flowchart():
    """Delete a flowchart from generated_cache for the current user by id."""
    if not session.get('logged_in'):
        return jsonify({'error': 'Unauthorized'}), 401
    user_email = session.get('user_email')
    data = request.get_json(silent=True) or {}
    try:
        fc_id = int(data.get('id'))
    except Exception:
        return jsonify({'error': 'valid id is required'}), 400
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute(
            """
            DELETE FROM generated_cache
            WHERE id = ? AND user_email = ? AND generation_type = 'Flowchart'
            """,
            (fc_id, user_email),
        )
        deleted = c.rowcount
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'deleted': deleted})
    except Exception as e:
        print(f"[ERROR] Deleting flowchart: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': 'Internal server error'}), 500
@app.route('/generate_document', methods=['GET', 'POST'])
def generate_document_route():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
   
    # Initialize DB table on first access (safe to call multiple times)
    init_documents_table()
   
    user_email = session.get('user_email')
   
    if request.method == 'POST':
        # Check if user has enough credits
        user_credits = get_user_credits(user_email)
   
        if user_credits < 10:
            available_docs = fetch_available_docs(user_email)
            return render_template('generate_document.html',
                                 error="Insufficient credits! You need at least 10 credits to generate a document. You currently have " + str(user_credits) + " credits.",
                                 available_docs=available_docs)
   
        title = request.form.get('title', '').strip()
        user_provided_title = bool(title)
        description = request.form.get('description', '').strip()
        doc_type = request.form.get('doc_type', '').strip()
        base_document_input = request.form.get('base_document_id', '').strip() or request.form.get('base_document', '').strip() # Selected base doc
        source_title = request.form.get('source_title', '').strip()
        file = request.files.get('file')
        filepath = None
        preview_block = ""
        file_url = ""
        auto_generated = False
        base_content = "" # Content from base document if selected
        full_content = "" # Initialize full_content to avoid UnboundLocalError
        uploaded_filename = None
        base_title = ""  # Initialize base_title for use in title computation
        base_title_core = ""
        selected_base_id = None
        selected_base_type = None
        base_loaded = False
       
        # -------- File Upload Handling --------
        if file and file.filename != '':
            if not allowed_file(file.filename):
                available_docs = fetch_available_docs(user_email)
                return render_template('generate_document.html',
                                     error="File type not supported.",
                                     available_docs=available_docs), 400
            upload_folder = get_user_upload_folder()
            uploaded_filename = file.filename
            filepath = os.path.join(upload_folder, secure_filename(file.filename))
            file.save(filepath)
            # Extract full content for auto-generation (limit to 4000 chars for prompt)
            full_content = read_text_preview(filepath, max_chars=4000) or ""
            preview_block = f"\n\n[AttachedTextPreview]\n{full_content}\n" if full_content else ""
            # Relative URL for serving
            rel_path = filepath.replace(os.getcwd(), '').lstrip(os.sep)
            file_url = f"/uploads/{rel_path.replace(os.sep, '/')}"
        
            # Prefer file name as title when user hasn't provided one
            if not title:
                try:
                    title = os.path.splitext(file.filename)[0] or title
                except Exception:
                    pass
            # Auto-generate title and description if not provided
            if not title or not description:
                auto_generated = True
                gen_title, gen_summary = generate_title_summary(full_content, doc_type)
                title = title or gen_title
                description = description or gen_summary
                print(f"[AI-AUTO] Generatd title: '{title}', summary: '{description[:100]}...'")
           
            # Compute file hash for extra
            file_hash = hashlib.sha256(full_content.encode('utf-8')).hexdigest() if full_content else None
        else:
            file_hash = None
       
        # -------- Base Document Handling --------
        if base_document_input:
            conn = None
            try:
                conn = sqlite3.connect('users.db')
                c = conn.cursor()
                row = None
                if base_document_input.isdigit():
                    selected_base_id = int(base_document_input)
                    c.execute("""
                        SELECT title, type, content FROM documents
                        WHERE id = ? AND user_email = ?
                    """, (selected_base_id, user_email))
                    row = c.fetchone()
                    if not row:
                        cache_doc = cache_get_document_by_id(selected_base_id)
                        if cache_doc and cache_doc.get("content"):
                            base_title = cache_doc.get("title") or base_document_input
                            selected_base_type = (cache_doc.get("extra") or {}).get("doc_type")
                            base_doc_content = cache_doc.get("content")
                            base_content = f"\n\n[BaseDocument: {base_title}]\n{base_doc_content}\n"
                            base_title_core = _strip_doc_type_suffix(base_title, doc_type or selected_base_type) or base_title.strip()
                            print(f"[BASE-DOC] Using base document from cache by id: '{base_title}' (id={selected_base_id})")
                            base_loaded = True
                else:
                    c.execute("""
                        SELECT title, type, content FROM documents
                        WHERE title = ? AND user_email = ?
                        ORDER BY datetime(timestamp) DESC
                        LIMIT 1
                    """, (base_document_input, user_email))
                    row = c.fetchone()

                if row:
                    base_title, selected_base_type, base_doc_content = row
                    base_content = f"\n\n[BaseDocument: {base_title}]\n{base_doc_content}\n"
                    print(f"[BASE-DOC] Using base document '{base_title}' (id={selected_base_id if selected_base_id is not None else 'n/a'})")
                    base_title_core = _strip_doc_type_suffix(base_title, doc_type or selected_base_type) or base_title.strip()
                    base_loaded = True
                if not base_loaded:
                    base_doc = cache_get_latest_by_type_title("Document", base_document_input)
                    if base_doc and base_doc.get("content"):
                        base_title = base_doc.get("title") or base_document_input
                        base_content = f"\n\n[BaseDocument: {base_title}]\n{base_doc['content']}\n"
                        extra_meta = base_doc.get("extra") or {}
                        selected_base_type = extra_meta.get("doc_type")
                        base_title_core = _strip_doc_type_suffix(base_title, doc_type or selected_base_type) or base_title.strip()
                        print(f"[BASE-DOC] Using base document from cache: '{base_title}'")
                        base_loaded = True
                    else:
                        print(f"[WARNING] Base document identifier '{base_document_input}' not found in DB or cache.")
            except Exception as e:
                print(f"[ERROR] Fetching base document: {e}")
                base_content = ""
            finally:
                if conn:
                    conn.close()

        if base_title_core and not user_provided_title:
            title = base_title_core
       
        # Fuzzy duplicate detection on auto-generated title (or provided title if no file)
        if auto_generated or (not title and (full_content or base_content)):
            existing_titles = get_all_document_titles()
            norm_title = title.lower().strip()
            best_score = 0
            best_match_title = None
            for et in existing_titles:
                norm_et = et.lower().strip()
                score = SequenceMatcher(None, norm_title, norm_et).ratio()
                if score > best_score:
                    best_score = score
                    best_match_title = et
            if best_score >= 0.80:
                print(f"[DUPLICATE] High similarity match found: '{best_match_title}' (score: {best_score:.2f})")
                # Fetch the existing document using the matched title (latest by type and title)
                matched_doc = cache_get_latest_by_type_title("Document", best_match_title)
                if matched_doc and matched_doc.get("content"):
                    # Deduct credits for retrieval
                    deduct_credits(user_email, 10)
                    update_session_credits()
                    log_generation(user_email, "Document (duplicate)", best_match_title, 10)
                    # Render with message
                    return render_template(
                        'document_result.html',
                        generated_text=matched_doc["content"],
                        title=best_match_title,
                        message="✅ Returning existing document — duplicate detected"
                    )
                else:
                    print("[WARNING] Matched title found but no content in DB. Proceeding to generate new.")
       
        # Compute final title using AI, file name, or description and append type suffix
        title = _compute_final_title(title, doc_type, (uploaded_filename if uploaded_filename else None), full_content, description)
        # If using base document and no explicit title, reuse base doc title with suffix
        if (not uploaded_filename) and base_title:
            title = _with_type_suffix(base_title, doc_type)
        # -------- Cache Check --------
        base_document_key = selected_base_id if selected_base_id is not None else (base_title or base_document_input or None)

        cache_extra = {
            "doc_type": doc_type,
            "auto_generated": auto_generated,
            "file_url": file_url if file_url else None,
            "file_hash": file_hash,
            "base_document": base_document_key # Include base in cache key
        }
        fp = _compute_fingerprint("Document", title, description + (preview_block or "") + base_content, cache_extra)
        cached = cache_get(fp)
        if cached and cached.get("content"):
            # Deduct credits on cache hit as well
            deduct_credits(user_email, 10)
            update_session_credits()
            log_generation(user_email, "Document (cache)", title or "Untitled Document", 10)
            # Do not overwrite downloads on cache hit; preserve user edits
            print(f"[CACHE] Document already present for '{title}'. No need to generate. Preserving downloads.")
            # Prefer edited file from downloads if present
            dl_base = get_download_folder_for(title or "Document")
            type_part = (_safe_name(doc_type or 'DEFAULT')).lower()
            dl_folder = os.path.join(dl_base, _safe_name(doc_type or 'DEFAULT'))
            edited = read_text_if_exists(os.path.join(dl_folder, f"{_safe_name(title or 'document')}_{type_part}.txt"))
            render_text = edited if (edited is not None and edited.strip()) else cached["content"]
            return render_template(
                'document_result.html',
                generated_text=render_text,
                title=title or "Generated Document",
                message="⚡ Loaded from cache — no new generation needed"
            )
       
        # If exact fingerprint not found, try latest by type+title+doc_type override
        latest = cache_get_latest_document_by_title_and_type(title, doc_type)
        if latest and latest.get("content"):
            deduct_credits(user_email, 10)
            update_session_credits()
            log_generation(user_email, f"Document (override:{doc_type})", title or "Untitled Document", 10)
            print(f"[CACHE-OVERRIDE] Using latest edited Document for '{title}' with type '{doc_type}'.")
            # Prefer edited file from downloads if present
            dl_base = get_download_folder_for(title or "Document")
            type_part = (_safe_name(doc_type or 'DEFAULT')).lower()
            dl_folder = os.path.join(dl_base, _safe_name(doc_type or 'DEFAULT'))
            edited = read_text_if_exists(os.path.join(dl_folder, f"{_safe_name(title or 'document')}_{type_part}.txt"))
            render_text = edited if (edited is not None and edited.strip()) else latest["content"]
            return render_template(
                'document_result.html',
                generated_text=render_text,
                title=title or "Generated Document",
                message="⚡ Loaded from recent edits — no new generation needed"
            )
       
        # -------- Prompt Templates --------
        doc_prompts = {
            "BRD": (
                "Create a Business Requirement Document (BRD) for the given project.\n"
                "Use very simple language so non-technical Indian clients can understand.\n"
                "Avoid complex or corporate words.\n"
                "Document Structure (8 sections):\n"
                "1. Project Overview – Short summary of what the project is and why it is needed.\n"
                "2. Business Objective – Explain the problem and benefit of the project.\n"
                "3. Scope of Work – Clearly state what is included and not included.\n"
                "4. Key Features / Modules – List main features in simple language.\n"
                "5. Deliverables – Mention what the client will receive (app, website, dashboard, etc.).\n"
                "6. Timeline – Provide estimated milestones or delivery duration.\n"
                "7. RAID – Add simple points under Risks, Assumptions, Issues, Dependencies.\n"
                "8. Costing & Conclusion – Add costing note and short summary of business benefits.\n"
                "Output should be plain text with numbered sections and short paragraphs."
            ),

            "SRS": (
                "Generate a Software Requirements Specification (SRS) document following IEEE standards.\n"
                "Use formal language with numbered headings.\n"
                "Avoid bullet points; write in detailed paragraphs.\n"
                "Document Structure (8 sections):\n"
                "1. Introduction – Purpose, scope, definitions, references.\n"
                "2. System Overview – General understanding of the system.\n"
                "3. Functional Requirements – Detailed description of each feature.\n"
                "4. User & System Interaction – Inputs, outputs, use cases.\n"
                "5. Interface Requirements – UI, hardware, software, communication.\n"
                "6. System Constraints – Limits, assumptions, dependencies.\n"
                "7. Non-Functional Requirements – Security, performance, reliability.\n"
                "8. Appendices – Glossary, supporting details.\n"
                "Generate in chunks (only 2 sections per output)."
            ),

            "Project Overview": (
                "Create a short project overview document in easy language.\n"
                "Each bullet point must be inside double quotes (\"\").\n"
                "Document Structure (8 sections):\n"
                "1. Project Title.\n"
                "2. Objective / Goal.\n"
                "3. Key Features (User + Admin).\n"
                "4. Tech Stack Used.\n"
                "5. Workflow / How It Works.\n"
                "6. Future Enhancements.\n"
                "7. Team / Contact Details.\n"
                "8. Summary / Closing Note."
            ),

            "FRS": (
                "Generate a Functional Requirements Specification (FRS).\n"
                "Use detailed explanation with numbered sections (1, 1.1, 1.1.1).\n"
                "Do not use bullet points. Use tables and examples.\n"
                "Document Structure (8 sections):\n"
                "1. Document Overview – Version, authors, approvals.\n"
                "2. Purpose – Why this system is being built.\n"
                "3. Functional Requirements – Detailed feature explanation.\n"
                "4. User Modules – Customer, Admin, Super Admin.\n"
                "5. Configuration Features – Business rules, settings.\n"
                "6. Reporting & Analytics – Data reports and dashboards.\n"
                "7. Security & Access Control – Roles, permissions.\n"
                "8. System Architecture – Tech stack and diagrams.\n"
                "Generate in chunks (2 sections per output)."
            ),

            "DEFAULT": (
                "Create a professional technical document. Use numbered headings. Avoid bullet symbols."
            )
        }

        prompt_instructions = doc_prompts.get(doc_type, doc_prompts["DEFAULT"])
       
        # -------- Break into Chunks --------
        # Note: Your original code has only one chunk active; uncomment others if needed for multi-chunk generation
        chunks = [
            "Write Section 1 abd 2 in full detail dont use numbers in sub heading or any other line expacted main heading.",
            "continue with 3 and 4 in full detail dont use numbers in sub heading or any other line expacted main heading.",
            "continue with 5 and 6 in full detaildont use numbers in sub heading or any other line expacted main heading.",
            "finish with 7 and 8 in full detail dont use numbers in sub heading or any other line expacted main heading.",
            # "Finish with 9 (Glossary) in full detail dont use numbers in sub heading or any other line expacted main heading."
        ]
        all_parts = []
        for idx, chunk_instruction in enumerate(chunks, start=1):
            chunk_prompt = (
                f"{prompt_instructions}\n\n"
                f"Document Title: {title or 'Untitled'}\n"
                f"Project Description: {description or 'No description'}\n"
                f"{preview_block}\n"
                f"{base_content}\n\n" # Include base document content
                f"👉 Generate this part: {chunk_instruction}\n"
                f"Make it simple detailed, with multiple paragraphs, tables, and examples."
            )
            print(f"🔹 Generating chunk {idx}...")
            generated_chunk = openai_generate(chunk_prompt, retries=7)
            all_parts.append(generated_chunk)
        final_document = "\n\n".join(all_parts)
        # Use final generated document as a source to refine the title if needed
        try:
            title = _compute_final_title(title, doc_type, (uploaded_filename if uploaded_filename else None), final_document, description)
        except Exception:
            pass
        # If generated via file upload, enforce filename-based title with suffix
        if uploaded_filename:
            try:
                stem = os.path.splitext(uploaded_filename)[0]
                if stem and stem.strip():
                    title = _with_type_suffix(stem.strip(), doc_type, uploaded_filename)
            except Exception:
                pass
        # If using base document and no explicit title, reuse base doc title with suffix
        if (not uploaded_filename) and base_title and not user_provided_title:
            title = _with_type_suffix(base_title_core or base_title, doc_type)
        # Save to cache
        try:
            cache_put(fp, user_email, "Document", title, description, cache_extra, final_document)
        except Exception as _:
            pass
        # Persist to downloads under type-specific subfolder to avoid mixing
        dl_base = get_download_folder_for(title or "Document")
        dl_folder = os.path.join(dl_base, _safe_name(doc_type or 'DEFAULT'))
        type_part = (_safe_name(doc_type or 'DEFAULT')).lower()
        write_text_file(dl_folder, f"{_safe_name(title or 'document')}_{type_part}.txt", final_document)
   
        # Save document to documents table
        try:
            conn = sqlite3.connect('users.db')
            c = conn.cursor()
            c.execute("""
                INSERT INTO documents (title, type, user_email, content, timestamp)
                VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
            """, (title or "Untitled Document", doc_type or "DEFAULT", user_email, final_document))
            conn.commit()
            conn.close()
            print(f"[INFO] Document saved to database: {title}, type: {doc_type}")
        except Exception as e:
            print(f"[ERROR] Saving document to database: {e}")
   
        # Deduct credits after successful generation
        deduct_credits(user_email, 10)
        update_session_credits()
   
        # Log generation activity
        log_generation(user_email, "Document", title or "Untitled Document", 10)
        return render_template(
            'document_result.html',
            generated_text=final_document,
            title=title or "Generated Document",
            message="⚡ Generated new document — no close match found"
        )
   
    # -------- GET Request: Render Form with Available Docs --------
    available_docs = fetch_available_docs(user_email)
    return render_template('generate_document.html', available_docs=available_docs)
# ------------------ Document Update Route ------------------
@app.route('/update_document', methods=['POST'])
def update_document():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    # Check if user has enough credits
    user_email = session.get('user_email')
    user_credits = get_user_credits(user_email)
    if user_credits < 10:
        return render_template('document_result.html',
                               error="Insufficient credits! You need at least 10 credits to update a document. You currently have " + str(user_credits) + " credits.",
                               generated_text=session.get('last_generated_text', ''))
    current_content = request.form.get('current_content', '').strip()
    update_requirement = request.form.get('update_requirement', '').strip()
    if not current_content:
        return render_template('document_result.html',
                               error="No current document content found.",
                               generated_text='')
    if not update_requirement:
        return render_template('document_result.html',
                               error="Please provide update requirements.",
                               generated_text=current_content)
    # Get original title and doc_type from session or form (assuming stored in session during generation)
    title = session.get('document_title', 'Updated Document')
    doc_type = session.get('document_type', 'DEFAULT')
    # Combined prompt: Send full current content + update requirement to regenerate FULL updated document
    combined_prompt = f"""
    Here is the FULL current document content (preserve structure, numbering, and key details where possible):
    {current_content}
    Now, update and regenerate the ENTIRE document based on these requirements:
    {update_requirement}
    Output the complete, updated document in the same format and style as the original. Make it comprehensive, detailed, and ensure all sections are fully revised where needed. Do not summarize—provide the full regenerated text.
    """
    # Use the same prompt template style as original generation
    doc_prompts = {
        "BRD": "Generate a very comprehensive, extremely detailed Business Requirements Document (BRD)... [same as original]",
        # ... (keep the same doc_prompts dict from generate_document)
        "DEFAULT": "Create a professional technical document. Use numbered headings and lists. Avoid asterisk symbols. Incorporate the updates fully."
    }
    prompt_instructions = doc_prompts.get(doc_type, doc_prompts["DEFAULT"])
    full_prompt = f"{prompt_instructions}\n\n{combined_prompt}"
    # Generate the updated full document
    updated_document = openai_generate(full_prompt, retries=3, model_name="gpt-5")
    if "[ERROR]" in updated_document:
        return render_template('document_result.html',
                               error=f"Generation failed: {updated_document}",
                               generated_text=current_content)
    # Update session for title/type if needed
    session['last_generated_text'] = updated_document
    session['document_title'] = title
    session['document_type'] = doc_type
    # Save to cache (use a new fingerprint including update_requirement)
    cache_extra = {"doc_type": doc_type, "update_req": update_requirement[:100]} # Truncate for fingerprint
    fp = _compute_fingerprint("Document-Update", title, current_content[:500] + update_requirement, cache_extra) # Partial for uniqueness
    try:
        cache_put(fp, user_email, "Document", title, f"Updated: {update_requirement[:100]}", cache_extra, updated_document)
    except Exception:
        pass
    # Persist to downloads
    dl_base = get_download_folder_for(title or "Document")
    dl_folder = os.path.join(dl_base, _safe_name(doc_type or 'DEFAULT'))
    type_part = (_safe_name(doc_type or 'DEFAULT')).lower()
    write_text_file(dl_folder, f"{_safe_name(title or 'document')}_{type_part}_updated.txt", updated_document)
    # Deduct credits
    deduct_credits(user_email, 10)
    update_session_credits()
    # Log
    log_generation(user_email, "Document Update", title, 10)
    return render_template(
        'document_result.html',
        generated_text=updated_document,
        title=f"Updated: {title}"
    )
# ------------------ Flowchart Route ----------------
@app.route('/generate_flowchart', methods=['GET', 'POST'])
def generate_flowchart_route():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    if request.method == 'POST':
        # Check if user has enough credits
        user_email = session.get('user_email')
        user_credits = get_user_credits(user_email)
   
        if user_credits < 10:
            return render_template('generate_flowchart.html',
                                 error="Insufficient credits! You need at least 10 credits to generate a flowchart. You currently have " + str(user_credits) + " credits.")
        t_raw = request.form.get('title')
        d_raw = request.form.get('description')
        title = (t_raw if isinstance(t_raw, str) else (t_raw[0] if isinstance(t_raw, list) and t_raw else '')).strip()
        description = (d_raw if isinstance(d_raw, str) else (d_raw[0] if isinstance(d_raw, list) and d_raw else '')).strip()
        file = request.files.get('file')
        frs_document_id = request.form.get('frs_document_id', '').strip()
        file_content = ""
        filename = "Untitled Flowchart"
        
        # Handle FRS document selection
        if frs_document_id and frs_document_id.isdigit():
            try:
                frs_doc = cache_get_document_by_id(int(frs_document_id))
                if frs_doc and frs_doc.get("content"):
                    # Use FRS content directly (limit to 8000 chars for consistency with file preview)
                    frs_content = frs_doc.get("content", "")
                    file_content = frs_content[:8000] if len(frs_content) > 8000 else frs_content
                    frs_title = frs_doc.get("title", "")
                    filename = frs_title or "Selected FRS"
                    # If no explicit title, use FRS title
                    if not title and frs_title:
                        title = frs_title
                    print(f"[FRS-DOC] Using FRS document: '{frs_title}' (id={frs_document_id})")
            except Exception as e:
                print(f"[ERROR] Fetching FRS document: {e}")
                import traceback
                traceback.print_exc()
        
        # Handle file upload (only if no FRS was selected or file takes precedence)
        if file and file.filename != '' and allowed_file(file.filename):
            upload_folder = get_user_upload_folder()
            filepath = os.path.join(upload_folder, secure_filename(file.filename))
            file.save(filepath)
            file_content = read_text_preview(filepath) or ""
            filename = file.filename
            # If no explicit title, derive from the uploaded filename (without extension)
            if not title:
                try:
                    title = os.path.splitext(filename)[0] or title
                except Exception:
                    pass
        # If no input provided, require at least one field; no random defaults
        if not title and not description and not file_content:
            return render_template('generate_flowchart.html')
        # Cache check (include file_content preview in fingerprint)
        cache_extra = {"filename": filename}
        fp = _compute_fingerprint("Flowchart", title, description + (file_content or ""), cache_extra)
        cached = cache_get(fp)
        if cached and cached.get("content"):
            deduct_credits(user_email, 10)
            update_session_credits()
            log_generation(user_email, "Flowchart (cache)", title or "Untitled Flowchart", 10)
            # Do not overwrite downloads on cache hit; preserve user edits
            print(f"[CACHE] Flowchart already present for '{title or filename}'. No need to generate. Preserving downloads.")
            # Prefer edited mermaid from downloads if present
            dl_folder = get_download_folder_for(title or filename or "Flowchart")
            edited = read_text_if_exists(os.path.join(dl_folder, f"{_safe_name(title or filename or 'flowchart')}_mermaid.txt"))
            render_text = edited if (edited is not None and edited.strip()) else cached["content"]
            return render_template(
                'flowchart_result.html',
                flowchart_mermaid_clean=render_text,
                filename=filename
            )
        # Latest edited override by type+title
        latest = cache_get_latest_by_type_title("Flowchart", title)
        if latest and latest.get("content"):
            deduct_credits(user_email, 10)
            update_session_credits()
            log_generation(user_email, "Flowchart (override)", title or "Untitled Flowchart", 10)
            print(f"[CACHE-OVERRIDE] Using latest edited Flowchart for '{title}'.")
            dl_folder = get_download_folder_for(title or filename or "Flowchart")
            edited = read_text_if_exists(os.path.join(dl_folder, f"{_safe_name(title or filename or 'flowchart')}_mermaid.txt"))
            render_text = edited if (edited is not None and edited.strip()) else latest["content"]
            return render_template(
                'flowchart_result.html',
                flowchart_mermaid_clean=render_text,
                filename=filename
            )
        mermaid_code = generate_mermaid_flowchart(title, description, file_content)
        # Save to cache
        try:
            # Ensure a non-empty title is stored in cache for listing
            fallback_title = title or (os.path.splitext(filename)[0] if filename else None) or "Untitled Flowchart"
            cache_put(fp, user_email, "Flowchart", fallback_title, description, cache_extra, mermaid_code)
        except Exception as _:
            pass
        # Persist to downloads
        dl_folder = get_download_folder_for(title or filename or "Flowchart")
        write_text_file(dl_folder, f"{_safe_name(title or filename or 'flowchart')}_mermaid.txt", mermaid_code)
   
        # Deduct credits after successful generation
        deduct_credits(user_email, 10)
        update_session_credits()
   
        # Log generation activity
        log_generation(user_email, "Flowchart", title or "Untitled Flowchart", 10)
        return render_template(
            'flowchart_result.html',
            flowchart_mermaid_clean=mermaid_code,
            filename=filename
        )
    return render_template('generate_flowchart.html')
#wireframe from flowchart
from flask import jsonify, session
# Using the existing SQLite-backed generated_cache table instead of an unresolved models module

@app.route('/api/flowcharts/<int:flowchart_id>', methods=['GET'])
def get_flowchart(flowchart_id):
    """
    Retrieve a specific flowchart by ID for the authenticated user.
    This implementation reads from the generated_cache SQLite table (generation_type='Flowchart').
    """
    if not session.get('logged_in'):
        return jsonify({"error": "Unauthorized"}), 401

    user_email = session.get('user_email')

    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute(
            """
            SELECT id, title, content, description, created_at
            FROM generated_cache
            WHERE id = ? AND user_email = ? AND generation_type = 'Flowchart'
            LIMIT 1
            """,
            (flowchart_id, user_email)
        )
        row = c.fetchone()
        conn.close()

        if not row:
            return jsonify({"error": "Flowchart not found"}), 404

        fc_id, title, content, description, created_at = row
        return jsonify({
            "id": fc_id,
            "title": title or "",
            "content": content or "",
            "description": description or "",
            "created_at": created_at
        })

    except Exception as e:
        print(f"[ERROR] Failed to fetch flowchart {flowchart_id}: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500
import json
import re
import os
from flask import jsonify, render_template, request, session, redirect, url_for
from openai import OpenAI  # Assuming OpenAI client is imported elsewhere

# Assuming existing helper functions: get_user_credits, deduct_credits, update_session_credits, log_generation,
# _compute_fingerprint, cache_get, cache_get_latest_by_type_title, cache_put, get_download_folder_for,
# read_text_if_exists, write_text_file, get_page_list, get_visual_map, draw_wireframe_from_map are defined elsewhere.

def get_flowchart_summary_and_title(flowchart_text):
    """
    Use OpenAI to extract a project-specific title and summary from flowchart text.
    """
    prompt = f"""
    You are a product analyst. Based on the following flowchart description, extract:
    - A concise project title that clearly states the project (NOT 'website'), e.g., 'School Management System', 'Inventory Management App'
    - A detailed summary describing purpose, primary users, key features, and main flows
    - A short project_type (e.g., 'web app', 'mobile app', 'platform', 'crm', 'erp', 'portal')
    - A short domain (e.g., 'education', 'healthcare', 'ecommerce', 'logistics', 'finance', 'real_estate')
    
    Flowchart Text: {flowchart_text}
    
    Respond ONLY with valid JSON in this exact format:
    {{
        "title": "Extracted project title (no 'Untitled', no 'Website')",
        "description": "Detailed summary with purpose, primary users, key features, and core flows",
        "project_type": "short project type",
        "domain": "short domain"
    }}
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-5",  # Or whichever model is preferred
            messages=[{"role": "user", "content": prompt}],
            max_completion_tokens=500
        )
        response_text = response.choices[0].message.content.strip()
        
        # Extract JSON from response
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            extracted = json.loads(json_match.group())
            raw_title = (extracted.get("title") or "").strip()
            project_type = (extracted.get("project_type") or "").strip()
            domain = (extracted.get("domain") or "").strip()
            description = (extracted.get("description") or "").strip()
            bad = (not raw_title) or ("untitled" in raw_title.lower()) or ("website" in raw_title.lower())
            if bad:
                # Build a better title from fields
                pt = project_type or "Project"
                dm = domain or ""
                parts = [p for p in [dm.title() if dm else None, pt.title()] if p]
                fallback_title = " ".join(parts) if parts else "Project"
                return fallback_title, description or (flowchart_text[:200] + "..." if len(flowchart_text) > 200 else flowchart_text)
            return raw_title, description
        
        # Fallback if no JSON
        return _infer_project_title(flowchart_text), flowchart_text[:200] + "..." if len(flowchart_text) > 200 else flowchart_text
    
    except Exception as e:
        print(f"[❌] Error extracting summary/title: {str(e)}")
        return _infer_project_title(flowchart_text), flowchart_text[:200] + "..."

def _infer_project_title(flow_text: str) -> str:
    """
    Heuristic fallback to infer a sensible project title from flowchart text.
    """
    try:
        text = (flow_text or "").lower()
        keywords_map = [
            ("school", "School Management System"),
            ("student", "School Management System"),
            ("hospital", "Hospital Management System"),
            ("patient", "Healthcare Appointment System"),
            ("clinic", "Clinic Management System"),
            ("inventory", "Inventory Management System"),
            ("stock", "Inventory Management System"),
            ("warehouse", "Warehouse Management System"),
            ("ecommerce", "Ecommerce Platform"),
            ("order", "Order Management System"),
            ("delivery", "Logistics & Delivery Platform"),
            ("ride", "Ride Sharing Platform"),
            ("crm", "CRM Platform"),
            ("lead", "CRM Platform"),
            ("finance", "Finance Management System"),
            ("loan", "Loan Management System"),
            ("bank", "Banking Portal"),
            ("real estate", "Real Estate CRM System"),
            ("property", "Real Estate CRM System"),
            ("hr", "HR Management System"),
            ("attendance", "Attendance Tracking System"),
            ("ticket", "Support Ticketing System"),
            ("support", "Support Ticketing System"),
            ("restaurant", "Restaurant Ordering System"),
            ("food", "Food Delivery Platform"),
        ]
        for kw, title in keywords_map:
            if kw in text:
                return title
        # Try to derive from first non-empty line
        for line in flow_text.splitlines():
            line = line.strip()
            if not line:
                continue
            # Skip mermaid header lines
            if line.lower().startswith("flowchart"):
                continue
            # Extract bracketed step text: A[Login] or B{Decision}
            m = re.search(r'\[(.*?)\]|\{(.*?)\}', line)
            if m:
                val = (m.group(1) or m.group(2) or "").strip()
                if val:
                    return f"{val} Project"
            # Otherwise pick words
            words = re.findall(r'[A-Za-z][A-Za-z0-9_-]+', line)
            if words:
                candidate = " ".join(words[:3]).title()
                return f"{candidate} Project"
        return "Project"
    except Exception:
        return "Project"

@app.route("/generate_wireframes_from_flowchart", methods=['GET', 'POST'])
def generate_wireframes_from_flowchart():
    """
    Generate wireframes from flowchart text: First summarize to get title/desc, then generate page list and wireframes.
    """
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    try:
        # Check if user has enough credits
        user_email = session.get('user_email')
        user_credits = get_user_credits(user_email)
    
        if user_credits < 10:
            return jsonify({"error": f"Insufficient credits! You need at least 10 credits to generate wireframes. You currently have {user_credits} credits."}), 400
    
        if request.method == 'POST':
            data = request.get_json()
            flowchart_text = data.get("flowchart_text", "").strip()
        
            if not flowchart_text:
                return jsonify({"error": "Flowchart text is required"}), 400
        
            print(f"[🚀] Starting wireframe generation from flowchart for user: {user_email}")
        
            # Step 0: Extract title and description from flowchart text using OpenAI
            print(f"[🔍] Extracting title and summary from flowchart...")
            title, description = get_flowchart_summary_and_title(flowchart_text)
            print(f"[📝] Extracted Title: {title}")
            print(f"[📝] Extracted Description: {description}")
        
            if not title:
                title = "Untitled Website"
        
        else:
            # For GET, perhaps show a form, but assuming POST-only for API-like
            return jsonify({"error": "POST request with flowchart_text required"}), 400
    
        # Cache check for website wireframes (using extracted title/desc as key)
        cache_extra = {"flowchart_hash": hash(flowchart_text) % (2**32)}  # Simple hash for cache key
        fp = _compute_fingerprint("WebsiteWireframesFromFlowchart", title, description, cache_extra)
        cached = cache_get(fp)
        if cached and cached.get("content"):
            try:
                cached_payload = json.loads(cached["content"])  # {paths: [], pages: []}
                deduct_credits(user_email, 10)
                update_session_credits()
                log_generation(user_email, "Wireframe (cache from flowchart)", title or "Untitled Wireframe", 10)
                # Do not overwrite manifest on cache hit; preserve any user edits
                print(f"[CACHE] Wireframes already present for '{title}' from flowchart. Preserving downloads.")
                # Prefer edited manifest from downloads if present
                dl_folder = get_download_folder_for(title or "Website Wireframes from Flowchart")
                edited_text = read_text_if_exists(os.path.join(dl_folder, "wireframes_manifest.json"))
                if edited_text:
                    try:
                        cached_payload = json.loads(edited_text)
                    except Exception:
                        pass
                return render_template(
                    "wireframe_result.html",
                    filename=f"{title} Website Wireframes from Flowchart",
                    paths=json.dumps(cached_payload.get("paths", [])),
                    nodes=json.dumps(cached_payload.get("pages", [])),
                    website_title=title,
                    website_description=description
                )
            except Exception:
                pass
        
        # Latest edited override for website wireframes (uses manifest JSON)
        latest = cache_get_latest_by_type_title("WebsiteWireframesFromFlowchart", title)
        if latest and latest.get("content"):
            try:
                cached_payload = json.loads(latest["content"])  # {paths: [], pages: []}
                deduct_credits(user_email, 10)
                update_session_credits()
                log_generation(user_email, "Wireframe (override from flowchart)", title or "Untitled Wireframe", 10)
                print(f"[CACHE-OVERRIDE] Using latest edited Wireframes for '{title}' from flowchart.")
                dl_folder = get_download_folder_for(title or "Website Wireframes from Flowchart")
                edited_text = read_text_if_exists(os.path.join(dl_folder, "wireframes_manifest.json"))
                if edited_text:
                    try:
                        cached_payload = json.loads(edited_text)
                    except Exception:
                        pass
                return render_template(
                    "wireframe_result.html",
                    filename=f"{title} Website Wireframes from Flowchart",
                    paths=json.dumps(cached_payload.get("paths", [])),
                    nodes=json.dumps(cached_payload.get("pages", [])),
                    website_title=title,
                    website_description=description
                )
            except Exception:
                pass
        
        # Step 1: Get all website pages from OpenAI (using extracted title; could enhance prompt with description)
        print(f"[🔍] Getting website pages for '{title}' from OpenAI...")
        # Optionally, modify get_page_list to accept description if needed
        page_list_text = get_page_list(title)  # Assuming it uses title; enhance if possible
        print("GPT Page List:\n", page_list_text)
    
        try:
            website_pages = json.loads(page_list_text)
        except:
            print("[-] Failed to parse page list JSON. Exiting.")
            return jsonify({"error": "Failed to generate website pages"}), 500
    
        print(f"[📄] Generated {len(website_pages)} pages: {', '.join(website_pages)}")
    
        if not website_pages:
            return jsonify({"error": "Failed to generate website pages"}), 500
    
        # Step 2: Generate wireframes for each page
        print(f"[🎨] Generating wireframes for {len(website_pages)} pages...")
    
        # Sanitize folder name
        safe_folder_name = re.sub(r'[^a-zA-Z0-9_-]', '_', title.lower()) or "website_wireframes_from_flowchart"
        wireframe_folder = os.path.join('static', 'wireframes', safe_folder_name)
        os.makedirs(wireframe_folder, exist_ok=True)
        generated_paths = []
    
        # Generate wireframe for each page
        for i, page in enumerate(website_pages):
            try:
                print(f"[⚙️] Generating wireframes for page: {page}")
            
                # Get wireframe spec for this specific page (using title; could pass description)
                visual_map_text = get_visual_map(title, page)
                # print(f"GPT Visual Map for {page}:\n", visual_map_text)
            
                # Generate image
                safe_page_name = re.sub(r'[^a-zA-Z0-9_-]', '_', page.lower())
                filename = f"{safe_page_name}.png"
                draw_wireframe_from_map(visual_map_text, save_dir=wireframe_folder, filename=filename, page_name=page)
            
                # Create URL path
                url_path = os.path.join('wireframes', safe_folder_name, filename).replace('\\', '/')
                generated_paths.append(url_for('static', filename=url_path))
            
                print(f"[✅] Wireframe generated for: {page}")
            
            except Exception as e:
                print(f"[❌] Failed to generate wireframe for page: {page} -> {str(e)}")
                continue
    
        if not generated_paths:
            return jsonify({"error": "Failed to generate any wireframes"}), 500
    
        # Persist generated paths to cache
        try:
            cache_payload = json.dumps({"paths": generated_paths, "pages": website_pages})
            cache_put(fp, user_email, "WebsiteWireframesFromFlowchart", title, description, cache_extra, cache_payload)
        except Exception as _:
            pass
        
        # Write manifest into downloads folder
        dl_folder = get_download_folder_for(title or "Website Wireframes from Flowchart")
        write_text_file(dl_folder, "wireframes_manifest.json", json.dumps({"paths": generated_paths, "pages": website_pages}, ensure_ascii=False, indent=2))
        
        # Deduct credits after successful generation
        deduct_credits(user_email, 10)
        update_session_credits()
    
        # Log generation activity
        log_generation(user_email, "Wireframe from Flowchart", title or "Untitled Wireframe", 10)
    
        print(f"[🎉] Successfully generated {len(generated_paths)} wireframes from flowchart!")
    
        return render_template(
            "wireframe_result.html",
            filename=f"{title} Website Wireframes from Flowchart",
            paths=json.dumps(generated_paths),
            nodes=json.dumps(website_pages),
            website_title=title,
            website_description=description
        )
    
    except Exception as e:
        print(f"[💥] Error in wireframe generation from flowchart: {str(e)}")
        return jsonify({"error": f"Error generating wireframes from flowchart: {str(e)}"}), 500

# ------------------ Wireframe Generation Route ------------------
@app.route('/generate_wireframe', methods=['GET', 'POST'])
def generate_wireframe_route():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    if request.method == 'POST':
        # Check if user has enough credits
        user_email = session.get('user_email')
        user_credits = get_user_credits(user_email)
    
        if user_credits < 10:
            return render_template('generate_wireframe.html',
                                 error="Insufficient credits! You need at least 10 credits to generate a wireframe. You currently have " + str(user_credits) + " credits.")
    
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        base_flowchart_id = request.form.get('base_flowchart_id', '').strip()
        
        # If base flowchart is provided, fetch it and use its mermaid code
        if base_flowchart_id:
            try:
                conn = sqlite3.connect('users.db')
                c = conn.cursor()
                c.execute("""
                    SELECT title, content FROM generated_cache 
                    WHERE id = ? AND user_email = ? AND generation_type = 'Flowchart'
                """, (base_flowchart_id, user_email))
                row = c.fetchone()
                conn.close()
                
                if row:
                    base_title, base_mermaid = row
                    print(f"[BASE-FLOWCHART] Using flowchart ID {base_flowchart_id}: '{base_title}'")
                    # Use the flowchart's mermaid code to generate wireframes
                    # Parse mermaid to extract nodes and generate wireframes for each
                    # For now, we'll use the title and description from the flowchart
                    if not title:
                        title = base_title or "Wireframe"
                    if not description:
                        description = f"Wireframes based on flowchart: {base_title}"
                    # You can add logic here to parse mermaid and generate wireframes for nodes
                else:
                    print(f"[WARNING] Base flowchart ID '{base_flowchart_id}' not found.")
            except Exception as e:
                print(f"[ERROR] Fetching base flowchart: {e}")
    
        if not title:
            return "Website name is required.", 400
        # Cache check for wireframe flowchart
        cache_extra = {}
        fp = _compute_fingerprint("Wireframe", title, description, cache_extra)
        cached = cache_get(fp)
        if cached and cached.get("content"):
            deduct_credits(user_email, 10)
            update_session_credits()
            log_generation(user_email, "Wireframe (cache)", title or "Untitled Wireframe", 10)
            # Do not overwrite downloads on cache hit; preserve user edits
            print(f"[CACHE] Wireframe flowchart already present for '{title}'. No need to generate. Preserving downloads.")
            dl_folder = get_download_folder_for(title or "Wireframe")
            edited = read_text_if_exists(os.path.join(dl_folder, f"{_safe_name(title or 'wireframe')}_mermaid.txt"))
            render_text = edited if (edited is not None and edited.strip()) else cached["content"]
            return render_template(
                'flowchart_result.html',
                flowchart_mermaid_clean=render_text,
                filename=f"{title} Wireframe",
                title=title,
                description=description
            )
        # Latest edited override by type+title
        latest = cache_get_latest_by_type_title("Wireframe", title)
        if latest and latest.get("content"):
            deduct_credits(user_email, 10)
            update_session_credits()
            log_generation(user_email, "Wireframe (override)", title or "Untitled Wireframe", 10)
            print(f"[CACHE-OVERRIDE] Using latest edited Wireframe for '{title}'.")
            dl_folder = get_download_folder_for(title or "Wireframe")
            edited = read_text_if_exists(os.path.join(dl_folder, f"{_safe_name(title or 'wireframe')}_mermaid.txt"))
            render_text = edited if (edited is not None and edited.strip()) else latest["content"]
            return render_template(
                'flowchart_result.html',
                flowchart_mermaid_clean=render_text,
                filename=f"{title} Wireframe",
                title=title,
                description=description
            )
        # Generate a simple flowchart for the wireframe
        mermaid_code = generate_mermaid_flowchart(title, description)
        # Save cache
        try:
            cache_put(fp, user_email, "Wireframe", title, description, cache_extra, mermaid_code)
        except Exception as _:
            pass
        # Persist to downloads
        dl_folder = get_download_folder_for(title or "Wireframe")
        write_text_file(dl_folder, f"{_safe_name(title or 'wireframe')}_mermaid.txt", mermaid_code)
    
        # Deduct credits after successful generation
        deduct_credits(user_email, 10)
        update_session_credits()
    
        # Log generation activity
        log_generation(user_email, "Wireframe", title or "Untitled Wireframe", 10)
    
        return render_template(
            'flowchart_result.html',
            flowchart_mermaid_clean=mermaid_code,
            filename=f"{title} Wireframe",
            title=title,
            description=description
        )
    return render_template('generate_wireframe.html')
# ---------------- Wireframe Generator ----------------
import json
def extract_nodes_from_mermaid(mermaid_code):
    """
    Extracts all node labels from Mermaid flowchart code.
    Example: A[Start] --> B[Process] -> ['Start', 'Process']
    """
    if not mermaid_code or not isinstance(mermaid_code, str):
        return []
    found = re.findall(r"\[([^\]]+)\]", mermaid_code)
    unique_nodes = []
    for label in found:
        cleaned = label.strip()
        if cleaned and cleaned not in unique_nodes:
            unique_nodes.append(cleaned)
    return unique_nodes
# --- Helper function to extract nodes from mermaid code ---
@app.route('/delete_wireframe', methods=['POST'])
def delete_wireframes():
    folder_path = os.path.join('static', 'wireframes')
    if not os.path.exists(folder_path):
        return jsonify({"status": "error", "message": "Folder does not exist"}), 404
    data = request.data.decode('utf-8')
    print("Delete request received for:", data)
    files = glob.glob(os.path.join(folder_path, '*')) # all files + subdirs
    deleted_items = []
    for path in files:
        try:
            if os.path.isfile(path): # normal file
                os.remove(path)
            elif os.path.isdir(path): # folder
                shutil.rmtree(path)
            deleted_items.append(os.path.basename(path))
        except Exception as e:
            print(f"Failed to delete {path}: {e}")
    return jsonify({"status": "ok", "deleted_items": deleted_items})
@app.route("/generate_website_wireframes", methods=['GET', 'POST'])
def generate_website_wireframes():
    """
    Generate wireframes for all pages of a website using OpenAI to get page list first.
    """
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    try:
        # Check if user has enough credits
        user_email = session.get('user_email')
        user_credits = get_user_credits(user_email)
    
        if user_credits < 10:
            return jsonify({"error": f"Insufficient credits! You need at least 10 credits to generate wireframes. You currently have {user_credits} credits."}), 400
    
        data = request.get_json()
        title = data.get("title", "").strip()
        description = data.get("description", "").strip()
    
        if not title:
            return jsonify({"error": "Website title is required"}), 400
        print(f"[🚀] Starting website wireframe generation for: {title}")
    
        # Cache check for website wireframes (paths list as JSON)
        cache_extra = {}
        fp = _compute_fingerprint("WebsiteWireframes", title, description, cache_extra)
        cached = cache_get(fp)
        if cached and cached.get("content"):
            try:
                cached_payload = json.loads(cached["content"]) # {paths: [], pages: []}
                deduct_credits(user_email, 10)
                update_session_credits()
                log_generation(user_email, "Wireframe (cache)", title or "Untitled Wireframe", 10)
                # Do not overwrite manifest on cache hit; preserve any user edits
                print(f"[CACHE] Website wireframes already present for '{title}'. No need to generate. Preserving downloads.")
                # Prefer edited manifest from downloads if present
                dl_folder = get_download_folder_for(title or "Website Wireframes")
                edited_text = read_text_if_exists(os.path.join(dl_folder, "wireframes_manifest.json"))
                if edited_text:
                    try:
                        cached_payload = json.loads(edited_text)
                    except Exception:
                        pass
                return render_template(
                    "wireframe_result.html",
                    filename=f"{title} Website Wireframes",
                    paths=json.dumps(cached_payload.get("paths", [])),
                    nodes=json.dumps(cached_payload.get("pages", [])),
                    website_title=title,
                    website_description=description
                )
            except Exception:
                pass
        # Latest edited override for website wireframes (uses manifest JSON)
        latest = cache_get_latest_by_type_title("WebsiteWireframes", title)
        if latest and latest.get("content"):
            try:
                cached_payload = json.loads(latest["content"]) # {paths: [], pages: []}
                deduct_credits(user_email, 10)
                update_session_credits()
                log_generation(user_email, "Wireframe (override)", title or "Untitled Wireframe", 10)
                print(f"[CACHE-OVERRIDE] Using latest edited Website Wireframes for '{title}'.")
                dl_folder = get_download_folder_for(title or "Website Wireframes")
                edited_text = read_text_if_exists(os.path.join(dl_folder, "wireframes_manifest.json"))
                if edited_text:
                    try:
                        cached_payload = json.loads(edited_text)
                    except Exception:
                        pass
                return render_template(
                    "wireframe_result.html",
                    filename=f"{title} Website Wireframes",
                    paths=json.dumps(cached_payload.get("paths", [])),
                    nodes=json.dumps(cached_payload.get("pages", [])),
                    website_title=title,
                    website_description=description
                )
            except Exception:
                pass
        # Step 1: Get all website pages from OpenAI
        print(f"[🔍] Getting website pages for '{title}' from OpenAI...")
        page_list_text = get_page_list(title)
        print("GPT Page List:\n", page_list_text)
    
        try:
            website_pages = json.loads(page_list_text)
        except:
            print("[-] Failed to parse page list JSON. Exiting.")
            return jsonify({"error": "Failed to generate website pages"}), 500
    
        print(f"[📄] Generated {len(website_pages)} pages: {', '.join(website_pages)}")
    
        if not website_pages:
            return jsonify({"error": "Failed to generate website pages"}), 500
    
        # Step 2: Generate wireframes for each page
        print(f"[🎨] Generating wireframes for {len(website_pages)} pages...")
    
        # Sanitize folder name
        safe_folder_name = re.sub(r'[^a-zA-Z0-9_-]', '_', title.lower()) or "website_wireframes"
        wireframe_folder = os.path.join('static', 'wireframes', safe_folder_name)
        os.makedirs(wireframe_folder, exist_ok=True)
        generated_paths = []
    
        # Generate wireframe for each page
        for i, page in enumerate(website_pages):
            try:
                print(f"[⚙️] Generating wireframes for page: {page}")
            
                # Get wireframe spec for this specific page
                visual_map_text = get_visual_map(title, page)
                # print(f"GPT Visual Map for {page}:\n", visual_map_text)
            
                # Generate image
                safe_page_name = re.sub(r'[^a-zA-Z0-9_-]', '_', page.lower())
                filename = f"{safe_page_name}.png"
                draw_wireframe_from_map(visual_map_text, save_dir=wireframe_folder, filename=filename, page_name=page)
            
                # Create URL path
                url_path = os.path.join('wireframes', safe_folder_name, filename).replace('\\', '/')
                generated_paths.append(url_for('static', filename=url_path))
            
                print(f"[✅] Wireframe generated for: {page}")
            
            except Exception as e:
                print(f"[❌] Failed to generate wireframe for page: {page} -> {str(e)}")
                continue
    
        if not generated_paths:
            return jsonify({"error": "Failed to generate any wireframes"}), 500
    
        # Persist generated paths to cache
        try:
            cache_payload = json.dumps({"paths": generated_paths, "pages": website_pages})
            cache_put(fp, user_email, "WebsiteWireframes", title, description, cache_extra, cache_payload)
        except Exception as _:
            pass
        # Write manifest into downloads folder
        dl_folder = get_download_folder_for(title or "Website Wireframes")
        write_text_file(dl_folder, "wireframes_manifest.json", json.dumps({"paths": generated_paths, "pages": website_pages}, ensure_ascii=False, indent=2))
        # Deduct credits after successful generation
        deduct_credits(user_email, 10)
        update_session_credits()
    
        # Log generation activity
        log_generation(user_email, "Wireframe", title or "Untitled Wireframe", 10)
    
        print(f"[🎉] Successfully generated {len(generated_paths)} wireframes!")
    
        return render_template(
            "wireframe_result.html",
            filename=f"{title} Website Wireframes",
            paths=json.dumps(generated_paths),
            nodes=json.dumps(website_pages),
            website_title=title,
            website_description=description
        )
    except Exception as e:
        print(f"[💥] Error in website wireframe generation: {str(e)}")
        return jsonify({"error": f"Error generating website wireframes: {str(e)}"}), 500
def generate_wireframes():
    try:
        data = request.get_json()
        mermaid_code = data.get("mermaid_code", "")
        filename = data.get("filename", "wireframe")
        title = data.get("title", "")
        description = data.get("description", "")
        nodes = extract_nodes_from_mermaid(mermaid_code)
        if not nodes:
            return "No nodes found in mermaid code", 400
        paths = generate_wireframes_for_nodes(nodes, filename, title, description)
        return render_template(
            "wireframe_result.html",
            filename=filename,
            paths=json.dumps(paths),
            nodes=json.dumps(nodes)
        )
    except Exception as e:
        return f"Error generating wireframes: {str(e)}", 500
# --- New Route for Direct Website Wireframe Generation ---
def get_page_list(site_name, description=None):
    """GPT generates a list of at most 20 distinct pages/screens for the project's web/app UI"""
    system_prompt = """
You are an application information-architecture expert.
Output ONLY a JSON array (no markdown code fences) of at most 20 distinct page/screen names for this project's web/app UI.
Names should be simple kebab-case or snake_case and represent concrete screens (e.g., ["home", "login", "signup", "dashboard", "settings", "users_list", "user_details"]).
Do NOT add explanations, code blocks, or extra text.
"""
    if description and description.strip():
        user_prompt = (
            f"Given this project '{site_name}', generate at most 20 distinct page/screen names for the project's web/app UI. "
            f"Use this flowchart-derived summary to infer all necessary pages (including auth, dashboards, CRUD, workflows): {description}. "
            f"Return ONLY a JSON array of page/screen names."
        )
    else:
        user_prompt = (
            f"Generate at most 20 distinct page/screen names for the project '{site_name}'. "
            f"Return ONLY a JSON array."
        )
    response = client.chat.completions.create(
        model="gpt-5",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
    )
    return response.choices[0].message.content
def get_visual_map(site_name, page_name, description=None):
    """GPT generates a structured visual map for a specific page/screen"""
    system_prompt = """
You are a high-fidelity wireframe generator for web/app UIs.
Output ONLY a JSON array. Do NOT add explanations, code blocks, or extra text.
Each module must include:
- name
- x, y (top-left position)
- width, height
- columns (optional, default 1)
Keep it ultra detailed, structural.
Ensure positions start from 0,0, canvas around 1200x1000, and each module has sufficient width and height (minimum width 120, height 60) for the name text to fit comfortably without truncation or overflow.
Avoid overlapping modules. Leave at least 8px margins between modules. Reserve a clear header area if appropriate.
"""
    if description and description.strip():
        user_prompt = (
            f"Generate a universal high-fidelity wireframe for the project '{site_name}' — page/screen '{page_name}'. "
            f"Consider this flowchart-derived project summary: {description}. "
            f"Output JSON array with modules including name, x, y, width, height, columns. "
            f"Ensure no overlapping modules and readable text."
        )
    else:
        user_prompt = f"Generate a universal high-fidelity wireframe for the project '{site_name}', page/screen '{page_name}', as JSON with positions, sizes, and columns. Make sure each module has sufficient size for its label and no overlap."
    response = client.chat.completions.create(
        model="gpt-5",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
    )
    return response.choices[0].message.content
def draw_wireframe_from_map(json_text, save_dir="downloads", filename="wireframe.png", min_font=4, max_font=36, page_name=None):
    """Draw wireframe with Pillow, scaling font to fit inside boxes"""
    os.makedirs(save_dir, exist_ok=True)
    try:
        modules = json.loads(json_text)
    except:
        print("[-] Failed to parse JSON from GPT. Exiting.")
        return
    # Post-process: enforce minimum sizes and resolve overlaps to avoid any text overlap
    MIN_W, MIN_H = 120, 60
    MARGIN = 8
    for m in modules:
        m["width"] = max(MIN_W, int(m.get("width", MIN_W)))
        m["height"] = max(MIN_H, int(m.get("height", MIN_H)))
        m["x"] = int(m.get("x", 0))
        m["y"] = int(m.get("y", 0))
    # Simple overlap resolver: nudge later modules down/right until no overlap
    def overlaps(a, b, margin=0):
        return not (a["x"] + a["width"] + margin <= b["x"] or
                    b["x"] + b["width"] + margin <= a["x"] or
                    a["y"] + a["height"] + margin <= b["y"] or
                    b["y"] + b["height"] + margin <= a["y"])
    for i in range(len(modules)):
        for j in range(i):
            # While module i overlaps module j, move module i down
            while overlaps(modules[i], modules[j], margin=MARGIN):
                modules[i]["y"] = modules[j]["y"] + modules[j]["height"] + MARGIN
    # After vertical nudges, do a pass to ensure modules don't run into each other horizontally either
    for i in range(len(modules)):
        for j in range(i):
            if overlaps(modules[i], modules[j], margin=MARGIN):
                modules[i]["x"] = modules[j]["x"] + modules[j]["width"] + MARGIN
    # Canvas size
    max_x = max([m.get("x", 0) + m.get("width", 0) for m in modules])
    max_y = max([m.get("y", 0) + m.get("height", 0) for m in modules])
    header_height = 40 if page_name else 0
    width = max_x + 20
    height = max_y + 20 + header_height
    img = Image.new("L", (width, height), color=255)
    draw = ImageDraw.Draw(img)
    # Add page name in upper corner if provided
    if page_name:
        try:
            font = ImageFont.truetype("arial.ttf", 20)
        except:
            font = ImageFont.load_default()
        draw.text((10, 10), page_name, fill=0, font=font)
    def text_width(draw, text, font):
        bbox = draw.textbbox((0, 0), text, font=font)
        return bbox[2] - bbox[0]
    def text_height(draw, text, font):
        bbox = draw.textbbox((0, 0), text, font=font)
        return bbox[3] - bbox[1]
    def line_height(draw, font):
        return text_height(draw, 'Ay', font) + 2 # approximate line spacing
    def truncate_to_fit(draw, text, font, max_width, add_ellipsis=False):
        if text_width(draw, text, font) <= max_width:
            return text
        if add_ellipsis:
            ellipsis_width = text_width(draw, '...', font)
            max_width -= ellipsis_width
        i = 1
        while i <= len(text):
            if text_width(draw, text[:i], font) > max_width:
                break
            i += 1
        truncated = text[:i-1]
        if add_ellipsis and i > 1:
            truncated += '...'
        return truncated
    def wrap_text(draw, text, font, max_width):
        words = text.split()
        lines = []
        current_line = []
        for word in words:
            test_line = ' '.join(current_line + [word])
            if text_width(draw, test_line, font) <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                if text_width(draw, word, font) > max_width:
                    word = truncate_to_fit(draw, word, font, max_width, add_ellipsis=True)
                current_line = [word] if word else []
        if current_line:
            lines.append(' '.join(current_line))
        return lines
    def draw_text_in_box(draw, text, x, y, w, h, min_font, max_font):
        font_size = min(max_font, int(h * 0.5))
        wrapped_text = None
        font = None
        while font_size >= min_font:
            try:
                font = ImageFont.truetype("arial.ttf", font_size)
            except:
                font = ImageFont.load_default()
                font_size = min_font - 1 # to break
            lh = line_height(draw, font)
            max_lines = max(1, (h - 4) // lh)
            if max_lines < 1:
                font_size -= 1
                continue
            lines = wrap_text(draw, text, font, w - 20)
            if len(lines) <= max_lines:
                wrapped_text = '\n'.join(lines)
                break
            font_size -= 1
        if wrapped_text is None and font is not None: # use smallest font and truncate lines
            lh = line_height(draw, font)
            max_lines = max(1, (h - 4) // lh)
            lines = wrap_text(draw, text, font, w - 20)
            if len(lines) > max_lines:
                lines = lines[:max_lines]
                if max_lines > 0:
                    lines[-1] = truncate_to_fit(draw, lines[-1], font, w - 20, add_ellipsis=True)
            wrapped_text = '\n'.join(lines)
        # Ensure the text fits in height and width by reducing font if necessary
        if wrapped_text and font:
            while font_size > 1:
                try:
                    font = ImageFont.truetype("arial.ttf", font_size)
                except:
                    font = ImageFont.load_default()
                bbox = draw.multiline_textbbox((0, 0), wrapped_text, font=font)
                tw = bbox[2] - bbox[0]
                th = bbox[3] - bbox[1]
                if tw <= w - 10 and th <= h - 10:
                    break
                font_size -= 1
            else:
                # If still doesn't fit, don't draw text
                wrapped_text = ''
        if wrapped_text and font:
            bbox = draw.multiline_textbbox((0, 0), wrapped_text, font=font)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            tx = x + (w - tw) // 2
            ty = y + (h - th) // 2
            draw.multiline_text((tx, ty), wrapped_text, fill=0, font=font, align='center')
    for module in modules:
        name = module.get("name", "Module")
        x = module.get("x", 20)
        y = module.get("y", 20) + header_height
        w = max(module.get("width", 300), 1)
        h = max(module.get("height", 50), 1)
        cols = max(module.get("columns", 1), 1)
        if cols <= 1:
            x1, y1 = x + w, y + h
            draw.rectangle([x, y, x1, y1], outline=0, width=2)
            draw_text_in_box(draw, name, x, y, w, h, min_font, max_font)
        else:
            spacing = 10
            col_width = max((w - (cols - 1)*spacing)//cols, 1)
            for i in range(cols):
                cx0 = x + i*(col_width + spacing)
                cy0 = y
                cx1 = cx0 + col_width
                cy1 = y + h
                draw.rectangle([cx0, cy0, cx1, cy1], outline=0, width=2)
                text = f"{name} {i+1}"
                draw_text_in_box(draw, text, cx0, cy0, col_width, h, min_font, max_font)
    filepath = os.path.join(save_dir, filename)
    img.save(filepath)
    print(f"[✓] Wireframe saved at: {filepath}")
# ------------------ PDF Download ------------------
from flask import Flask, request, make_response
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from bs4 import BeautifulSoup
from PIL import Image
import io, os, re
from lxml import etree
from docx.oxml import OxmlElement
@app.route('/download_word', methods=['POST'])
def download_word():
    content = request.form.get('content')
    if not content:
        return "No content to export", 400
    from bs4 import BeautifulSoup
    plain_text = BeautifulSoup(content, "html.parser").get_text()
    from docx import Document
    from docx.shared import Inches, Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import parse_xml
    from docx.oxml.ns import nsdecls
    from lxml import etree
    from PIL import Image
    import io
    import re
    doc = Document()
    # Set margins (15mm ≈ 0.59 inches)
    for section in doc.sections:
        section.top_margin = Inches(0.59)
        section.bottom_margin = Inches(0.59)
        section.left_margin = Inches(0.59)
        section.right_margin = Inches(0.59)
    # Enable different first page header
    doc.sections[0].different_first_page_header_footer = True
    logo_path = 'static/images/logo.png'
    # Load the image once
    image = Image.open(logo_path).convert('RGBA')
    # For main logo: save as PNG
    logo_bytes = io.BytesIO()
    image.save(logo_bytes, format='PNG')
    logo_bytes.seek(0)
    # Add main logo to first page header
    first_header = doc.sections[0].first_page_header
    p = first_header.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER # Or LEFT if preferred
    run = p.add_run()
    run.add_picture(logo_bytes, width=Inches(2)) # Adjust size as needed
    # For watermark: reduce opacity
    alpha = image.getchannel('A')
    alpha = alpha.point(lambda p: int(p * 0.3)) # 30% opacity
    image.putalpha(alpha)
    # Save watermark as PNG
    watermark_bytes = io.BytesIO()
    image.save(watermark_bytes, format='PNG')
    watermark_bytes.seek(0)
    # Namespaces
    ns = {
        'wp': 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing',
        'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
        'pic': 'http://schemas.openxmlformats.org/drawingml/2006/picture',
        'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
    }
    # Function to add watermark to a header
    def add_watermark_to_header(header, watermark_bytes):
        p = header.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(watermark_bytes, width=Inches(5)) # Adjust size as needed
        # Get the drawing element (lxml)
        drawing = run._r[-1] # w:drawing
        # Get inline element
        inline = drawing[0] # wp:inline
        # Get extent values
        extent = inline.find('wp:extent', namespaces=ns)
        cx = extent.get('cx')
        cy = extent.get('cy')
        # Get graphic XML
        graphic = inline.find('a:graphic', namespaces=ns)
        graphic_xml = etree.tostring(graphic, encoding='unicode')
        # Remove inline from drawing
        drawing.remove(inline)
        # Create anchor XML
        anchor_xml = '<wp:anchor distT="0" distB="0" distL="0" distR="0" simplePos="0" relativeHeight="0" behindDoc="1" locked="0" layoutInCell="1" allowOverlap="1" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing">' + \
                     '<wp:simplePos x="0" y="0"/>' + \
                     '<wp:positionH relativeFrom="page"><wp:align>center</wp:align></wp:positionH>' + \
                     '<wp:positionV relativeFrom="page"><wp:align>center</wp:align></wp:positionV>' + \
                     '<wp:extent cx="' + cx + '" cy="' + cy + '"/>' + \
                     '<wp:effectExtent l="0" t="0" r="0" b="0"/>' + \
                     '<wp:wrapNone/>' + \
                     '<wp:docPr id="1" name="Watermark"/>' + \
                     '<wp:cNvGraphicFramePr/>' + \
                     graphic_xml + \
                     '</wp:anchor>'
        # Parse and add anchor
        anchor = parse_xml(anchor_xml)
        drawing.append(anchor)
    # Add watermark to first page header and default header
    add_watermark_to_header(first_header, watermark_bytes)
    add_watermark_to_header(doc.sections[0].header, watermark_bytes)
    lines = plain_text.split('\n')
    for line in lines:
        text = line.strip()
        if text:
            p = doc.add_paragraph(text)
            p.paragraph_format.line_spacing = 1.2
            p.paragraph_format.space_after = Pt(6)
            # Detect and style based on patterns
            if re.match(r'^[1-9]\d*\.\s', text): # Level 1: e.g., 1., 10.
                for run in p.runs:
                    run.text = run.text.upper()
                    run.bold = True
                    run.font.size = Pt(14)
                    run.font.name = 'Arial'
            elif re.match(r'^[1-9]\d*\.\d+\s', text): # Level 2: e.g., 1.1
                for run in p.runs:
                    run.bold = True
                    run.font.size = Pt(12)
                    run.font.name = 'Arial'
            elif re.match(r'^[1-9]\d*\.\d+\.\d+\s', text): # Level 3: e.g., 1.1.1
                for run in p.runs:
                    run.bold = True
                    run.font.size = Pt(12)
                    run.font.name = 'Arial'
            elif re.match(r'^[1-9]\d*\.\d+\.\d+\.\d+\s', text): # Level 4: e.g., 1.1.1.1
                for run in p.runs:
                    run.bold = True
                    run.font.size = Pt(12)
                    run.font.name = 'Arial'
            else:
                for run in p.runs:
                    run.font.size = Pt(12)
                    run.font.name = 'Arial'
    # If no content was added, add plain text as fallback (though unlikely now)
    if len(doc.paragraphs) == 0 and plain_text.strip():
        p = doc.add_paragraph(plain_text)
        p.paragraph_format.line_spacing = 1.2
        p.paragraph_format.space_after = Pt(6)
        for run in p.runs:
            run.font.name = 'Arial'
            run.font.size = Pt(12)
    # Save to bytes
    doc_bytes = io.BytesIO()
    doc.save(doc_bytes)
    doc_bytes.seek(0)
    response = make_response(doc_bytes.getvalue())
    response.headers['Content-Type'] = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    response.headers['Content-Disposition'] = 'attachment; filename=document.docx'
    return response
def add_floating_image(paragraph, image_stream, width, height, pos_x, pos_y):
    run = paragraph.add_run()
    inline = run.add_picture(image_stream, width=width, height=height)
    inline_xml = inline._inline.xml
    tree = etree.fromstring(inline_xml)
    nsmap = {
        'wp': "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
        'a': "http://schemas.openxmlformats.org/drawingml/2006/main",
        'pic': "http://schemas.openxmlformats.org/drawingml/2006/picture"
    }
    anchor = OxmlElement('wp:anchor')
    anchor.set('distT', '0'); anchor.set('distB', '0'); anchor.set('distL', '0'); anchor.set('distR', '0')
    anchor.set('simplePos', '0'); anchor.set('relativeHeight', '251658240'); anchor.set('behindDoc', '1')
    anchor.set('locked', '0'); anchor.set('layoutInCell', '1'); anchor.set('allowOverlap', '1')
    simple_pos = OxmlElement('wp:simplePos'); simple_pos.set('x', '0'); simple_pos.set('y', '0')
    anchor.append(simple_pos)
    position_h = OxmlElement('wp:positionH'); position_h.set('relativeFrom', 'page')
    pos_offset_h = OxmlElement('wp:posOffset'); pos_offset_h.text = str(pos_x)
    position_h.append(pos_offset_h); anchor.append(position_h)
    position_v = OxmlElement('wp:positionV'); position_v.set('relativeFrom', 'page')
    pos_offset_v = OxmlElement('wp:posOffset'); pos_offset_v.text = str(pos_y)
    position_v.append(pos_offset_v); anchor.append(position_v)
    extent = OxmlElement('wp:extent'); extent.set('cx', str(width.emu)); extent.set('cy', str(height.emu))
    anchor.append(extent)
    effect_extent = OxmlElement('wp:effectExtent'); effect_extent.set('l', '0'); effect_extent.set('t', '0')
    effect_extent.set('r', '0'); effect_extent.set('b', '0'); anchor.append(effect_extent)
    wrap_none = OxmlElement('wp:wrapNone'); anchor.append(wrap_none)
    doc_pr = OxmlElement('wp:docPr'); doc_pr.set('id', '1'); doc_pr.set('name', 'Watermark'); anchor.append(doc_pr)
    c_nv = OxmlElement('wp:cNvGraphicFramePr'); anchor.append(c_nv)
    graphic = tree.find('.//a:graphic', namespaces=nsmap)
    if graphic is not None:
        anchor.append(graphic)
    # FIX: instead of replacing inline directly, replace inside parent safely
    parent = inline._inline.getparent()
    parent.remove(inline._inline)
    parent.append(anchor)
# ------------------ Serve Uploaded Files ------------------
@app.route('/uploads/<path:filename>')
def serve_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
@app.route('/admin/download_approved_csv')
def download_approved_csv():
    """Download approved credit requests as CSV"""
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    user_email = session.get('user_email')
    if not is_admin(user_email):
        return "Access denied. Admin privileges required.", 403
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        # Get approved requests
        c.execute("""
            SELECT id, user_email, requested_credits, payment_amount, payment_proof,
                   created_at, approved_at, approved_by, image_path
            FROM credit_requests
            WHERE status = 'approved'
            ORDER BY approved_at DESC
        """)
        requests = c.fetchall()
    
        # Create CSV content
        import csv
        import io
    
        output = io.StringIO()
        writer = csv.writer(output)
    
        # Write header
        writer.writerow([
            'ID', 'User Email', 'Credits Requested', 'Payment Amount',
            'Payment Proof', 'Requested At', 'Approved At', 'Approved By', 'Image Path'
        ])
    
        # Write data
        for request in requests:
            writer.writerow(request)
    
        # Create response
        from flask import make_response
        response = make_response(output.getvalue())
        response.headers['Content-Type'] = 'text/csv'
        response.headers['Content-Disposition'] = f'attachment; filename=approved_credit_requests_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
    
        return response
    
    except Exception as e:
        return f"Error generating CSV: {str(e)}", 500
    finally:
        conn.close()
@app.route('/admin/clear_all_requests', methods=['POST'])
def clear_all_requests():
    """Clear all credit requests"""
    if not session.get('logged_in'):
        return jsonify({'success': False, 'error': 'Not logged in'}), 401
    user_email = session.get('user_email')
    if not is_admin(user_email):
        return jsonify({'success': False, 'error': 'Admin privileges required'}), 403
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    try:
        # Delete all requests
        c.execute("DELETE FROM credit_requests")
        deleted_count = c.rowcount
        conn.commit()
    
        return jsonify({
            'success': True,
            'message': f'Successfully cleared {deleted_count} requests'
        })
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
    finally:
        conn.close()

# ------------------ Run App ------------------
if __name__ == '__main__':
    app.run(debug=True)