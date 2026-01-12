import os
import requests
import base64
from datetime import datetime
import re
from typing import Optional, Tuple

# -------------- Gemini API Setup --------------
try:
    import google.generativeai as genai
    from dotenv import load_dotenv

    load_dotenv()  # Load .env file if present

    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    if OPENAI_API_KEY:
        genai.configure(api_key=OPENAI_API_KEY)
    else:
        print("⚠ WARNING: OPENAI_API_KEY not set. Gemini features will be skipped.")

except ImportError:
    genai = None
    OPENAI_API_KEY = None
    print("⚠ google-generativeai not installed. Install with: pip install google-generativeai")


# -------------- Utility: Load local format templates --------------
def load_format(filename):
    """
    Read a document format template file from 'sample' folder.
    """
    base_dir = os.path.dirname(os.path.abspath(__file__))
    sample_folder = os.path.join(base_dir, 'sample')
    filepath = os.path.join(sample_folder, filename)

    if not os.path.exists(filepath):
        return f"⚠ Template file not found: {filename}"

    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read()


# -------------- Gemini Safe Extract Helper --------------
def _extract_text(resp):
    """
    Safely extract the first text part from Gemini's response.
    """
    try:
        if hasattr(resp, "candidates") and resp.candidates:
            first_candidate = resp.candidates[0]
            if hasattr(first_candidate, "content") and hasattr(first_candidate.content, "parts"):
                for part in first_candidate.content.parts:
                    if hasattr(part, "text") and part.text:
                        return part.text
        return None
    except Exception:
        return None


# -------------- Gemini Text Generator --------------
def gemini_generate(prompt, retries=2, model_name="gemini-2.0-pro"):
    """
    Generate text using Gemini if available, with safe extraction and retry logic.
    Always returns a string; handles empty or list responses.
    """
    if not (genai and OPENAI_API_KEY):
        return f"[Local Placeholder Output]\nPrompt: {prompt}"

    try:
        model = genai.GenerativeModel(model_name)
    except Exception as e:
        return f"[Gemini Init Error] {str(e)}"

    last_error = None
    for _ in range(max(1, retries)):
        try:
            resp = model.generate_content(prompt)
            # Safely extract text
            text = _extract_text(resp)
            if isinstance(text, list):
                # join if list of strings
                text = "\n".join(str(t) for t in text if t)
            if text and str(text).strip():
                return str(text).strip()
        except Exception as e:
            last_error = e

    if last_error:
        return f"[Gemini API Error] {str(last_error)}"
    return "[Gemini] No valid text returned."


# ------------------ Mermaid extraction & validation ------------------
# ---------- Mermaid v11-safe helpers ----------
import re
from typing import Optional, Tuple

# Regex to detect fenced mermaid code
_MERMAID_FENCE_RE = re.compile(
    r"```(?:mermaid)?\s*\n(?P<code>[\s\S]+?)```", re.IGNORECASE
)

_FLOW_START_RE = re.compile(
    r"^\s*(flowchart\s+(?:TD|TB|BT|LR|RL)\b[\s\S]*)", re.IGNORECASE | re.MULTILINE
)

def _normalize_mermaid(code: str) -> str:
    if not code:
        return code
    return code.replace("&gt;", ">").replace("&lt;", "<").replace("&amp;", "&").strip()

def _strip_fences(code: str) -> str:
    if not code:
        return code
    code = re.sub(r"^```(?:\s*mermaid)?\s*\n", "", code, flags=re.IGNORECASE)
    code = re.sub(r"\n```$", "", code, flags=re.IGNORECASE)
    return code

def _ensure_flowchart_header(code: str) -> str:
    if not code:
        return code
    lines = code.strip().splitlines()
    first = lines[0].strip().lower()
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
    code = re.sub(r"(<--)\s*", "--> ", code)        # avoid left arrows
    code = re.sub(r"(?<!-)\.\->", "-.->", code)  # fix accidental '.->' to '-.->'
    code = re.sub(r"\s*-\.\->\s*", " -.-> ", code)  # spacing around dotted edge
  # spacing for dotted edge
    return code

def _extract_mermaid_only(text: str) -> Optional[str]:
    if not text:
        return None
    m = _MERMAID_FENCE_RE.search(text)
    if m and ('flowchart' in m.group("code") or 'graph' in m.group("code")):
        return m.group("code").strip()
    m2 = _FLOW_START_RE.search(text)
    if m2:
        return m2.group(1).strip()
    return None

def _basic_mermaid_validate(code: str) -> Tuple[bool, Optional[str]]:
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

def _fallback_mermaid(description: str) -> str:
    short_desc = (description or "Process").strip()
    if len(short_desc) > 40:
        short_desc = short_desc[:37] + "..."
    return f"flowchart TD\nA([Start]) --> B[{short_desc}]\nB --> C([End])\n"


# -------------- DOCUMENT GENERATION --------------
import re

def clean_text(text: str) -> str:
    """
    Clean AI-generated text by removing markdown symbols (#, *, -, •)
    and fixing extra spaces/newlines.
    """
    # Remove markdown headings (#, ##, ###) - more comprehensive
    text = re.sub(r'#+\s*', '', text)
    
    # Remove ** bold markdown
    text = re.sub(r'\*\*([^*]+)\*\*', r'\1', text)
    
    # Remove * italic markdown  
    text = re.sub(r'\*([^*]+)\*', r'\1', text)

    # Remove bullets (*, -, •) at start of lines
    text = re.sub(r'^[\*\-\•]\s*', '', text, flags=re.MULTILINE)
    
    # Remove remaining standalone * and # symbols
    text = re.sub(r'^\*+\s*', '', text, flags=re.MULTILINE)
    text = re.sub(r'^#+\s*', '', text, flags=re.MULTILINE)

    # Strip trailing/leading spaces
    text = text.strip()

    # Fix multiple blank lines into max 2
    text = re.sub(r'\n{3,}', '\n\n', text)

    return text



def generate_document(title, description, doc_type):
    """
    Generate a structured FRS/BRD/SRS/FRD document without markdown symbols.
    """

    # Base structure for each doc type
    if doc_type == "FRS":
        base_template = f"""
Document Title: {title}
Project Description: {description}

1. Document Overview
This Functional Requirements Specification (FRS) provides a detailed outline of the system's features, requirements, and constraints. It serves as a reference for developers, testers, and stakeholders.

1.1 Purpose
The purpose of this FRS is to define the functionalities and behavior of the system. It ensures all stakeholders have a shared understanding of the system’s goals.

1.2 Scope
This document covers all functional aspects of the project including user interactions, system operations, and constraints. Technical implementation details are excluded.

1.3 Target Audience
The audience includes project sponsors, development team, testers, business analysts, and stakeholders involved in this project.

2. Core Features
2.1 Home Page
The system will provide a user-friendly home page with easy navigation and access to important modules.

2.2 User Account Management
The platform will allow registration, login, profile management, and password recovery.

2.3 Product Browsing
Users can view, search, and filter products efficiently.

2.4 Shopping Cart and Checkout
Users can add/remove products, view cart summary, and proceed with secure payment.

2.5 Administration
Admins can manage products, orders, users, and generate reports.
"""
        return base_template.strip()

    elif doc_type == "BRD":
        base_template = f"""
Document Title: {title}
Project Description: {description}

1. Business Overview
This Business Requirements Document (BRD) describes the high-level business objectives, needs, and expectations of the project.

1.1 Purpose
The purpose of this BRD is to provide clarity on the business problem being solved, expected benefits, and alignment with organizational goals.

1.2 Scope
The BRD outlines project boundaries, key deliverables, and limitations. It serves as the foundation for subsequent technical and functional specifications.

1.3 Target Audience
The audience includes business stakeholders, sponsors, project managers, and analysts.

2. Business Objectives
2.1 Increase Efficiency
The system should streamline workflows and reduce manual effort.

2.2 Improve User Experience
Provide an intuitive, user-friendly interface for all users.

2.3 Enhance Decision-Making
Enable reporting and analytics to support strategic decisions.

3. Stakeholder Requirements
3.1 End Users
Require seamless navigation, search, and task completion.

3.2 Management
Need clear reports, dashboards, and KPIs to monitor performance.

3.3 Administrators
Require secure control over user access, data management, and operations.

4. Constraints and Assumptions
4.1 Constraints
The system must comply with regulatory standards and security policies.

4.2 Assumptions
Users will have basic digital literacy and access to internet-enabled devices.
"""
        return base_template.strip()

    # Agar SRS/FRD chahiye toh same style me template likh do
    format_files = {
        'SRS': 'srs_format.txt',
        'FRD': 'frd_format.txt'
    }

    if doc_type in format_files:
        template_text = load_format(format_files[doc_type])
        return template_text.replace("{TITLE}", title).replace("{DESCRIPTION}", description)

    return "❌ Unknown document type."


    # Load base template
    template_text = load_format(format_files[doc_type])
    base_result = template_text.replace("{TITLE}", title).replace("{DESCRIPTION}", description)

    # Enhance with Gemini
    gemini_prompt = (
        f"You are an expert technical writer. Enhance and expand the following {doc_type} document.\n"
        f"Title: {title}\n"
        f"Description: {description}\n"
        "Document draft:\n"
        f"{base_result}\n"
        "Make it professional, well-structured, and detailed. "
        "⚠️ Do NOT use Markdown symbols (*, #, -, •). Use plain text headings and numbering only."
    )
    
    raw_output = gemini_generate(gemini_prompt)
    return clean_text(raw_output)



# -------------- FLOWCHART GENERATION --------------
def generate_flowchart(description):
    """
    Generate a textual flowchart using Mermaid syntax for visualization.
    """
    gemini_prompt = (
        "Create a flowchart in Mermaid.js syntax for the process below.\n"
        "Use the format:\n"
        "flowchart TD\n"
        "     Start --> Step1 --> Step2 --> Decision{Is it OK?}\n"
        "     Decision -->|Yes| Step3 --> End\n"
        "     Decision -->|No| Step4 --> End\n"
        f"Process description: {description}\n"
        "Return only Mermaid syntax without extra text."
    )
    return gemini_generate(gemini_prompt)

# -------------- WIREFRAME GENERATION (UPDATED) --------------
def generate_wireframe(title: str, description: str, file_content: str = None):
    """
    Generate a professional website wireframe in Mermaid.js syntax.
    The layout should visually resemble a real webpage (Header on top,
    Hero below it, Main + Sidebar in middle, Footer at bottom).
    """

    gemini_prompt = (
        "You are a professional UI/UX designer and diagram generator. "
        "Create a **Mermaid.js wireframe layout** for a website/app.\n"
        "Rules:\n"
        "- Output ONLY raw Mermaid code (no markdown, no explanations).\n"
        "- Start with 'flowchart TD'.\n"
        "- Layout should visually look like a webpage screen:\n"
        "   • Header on top (full width)\n"
        "   • Hero section below header (full width)\n"
        "   • Main (left) and Sidebar (right) side-by-side in middle\n"
        "   • Footer at bottom (full width)\n"
        "- Use subgraph for each section.\n"
        "- Each section should have 3–6 realistic UI components "
        "(Logo, Nav, CTA, ProductGrid, Cards, Footer Links, etc.).\n"
        "- Arrange nodes so layout resembles actual webpage, not a process flow.\n\n"
        f"Website Title: {title}\n"
        f"Description: {description}\n"
        + (f"Attached File (first 2000 chars):\n{(file_content or '')[:2000]}\n\n" if file_content else "")
        + "Return only the Mermaid code."
    )

    # Call Gemini
    raw = gemini_generate(gemini_prompt, retries=3, model_name="gemini-1.5-pro")
    mermaid_code = _extract_mermaid_only(raw) or raw

    # Post-processing: cleanup (just in case)
    mermaid_code = mermaid_code.strip()

    # Validate
    ok, err = _basic_mermaid_validate(mermaid_code or "")
    if not ok:
        mermaid_code = _fallback_mermaid(title or description)

    return mermaid_code.strip()




# Example usage
if __name__ == "__main__":
    # Document Example
    print("--- Document Generation ---")
    print(generate_document("Car Enhancing System", "A system to improve car performance", "SRS"))

    # Flowchart Example
    print("\n--- Flowchart Generation ---")
    print(generate_flowchart("Online order placement and delivery tracking system."))

    # Wireframe Example (Now returns Mermaid syntax)
    print("\n--- Wireframe Generation ---")
    mermaid_output = generate_wireframe("E-Commerce Website", "An online platform for selling electronics.")
    print(mermaid_output)