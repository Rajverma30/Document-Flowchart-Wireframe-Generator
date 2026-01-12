import os
from dotenv import load_dotenv
import openai
from PIL import Image, ImageDraw, ImageFont
import re
import json

# Load OpenAI API key
load_dotenv()
client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def get_page_list(site_name):
    """GPT generates a list of at least 20 pages for the website"""
    system_prompt = """
You are a website structure expert.
Output ONLY a JSON array of at least 20 distinct page names for the website. Do NOT add explanations, code blocks, or extra text.
Example: ["homepage", "flights-search", "hotels-booking", ...]
"""
    user_prompt = f"Generate a list of at least 20 page names for {site_name}."

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
    )
    return response.choices[0].message.content

def get_visual_map(site_name, page_name):
    """GPT generates a structured visual map for a specific page"""
    system_prompt = """
You are a high-fidelity wireframe generator.
Output ONLY a JSON array. Do NOT add explanations, code blocks, or extra text.
Each module must include:
- name
- x, y (top-left position)
- width, height
- columns (optional, default 1)
Keep it ultra detailed, structural.
"""
    user_prompt = f"Generate a universal high-fidelity wireframe for {site_name}'s {page_name} page as JSON with positions, sizes, and columns."

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
    )
    return response.choices[0].message.content

def draw_wireframe_from_map(json_text, save_dir="downloads", filename="wireframe.png", min_font=8, max_font=36, page_name=None):
    """Draw wireframe with Pillow, scaling font to fit inside boxes"""
    os.makedirs(save_dir, exist_ok=True)

    try:
        modules = json.loads(json_text)
    except:
        print("[-] Failed to parse JSON from GPT. Exiting.")
        return

    # Canvas size
    width = max([m.get("x", 1024) + m.get("width", 0) for m in modules]) + 20
    height = max([m.get("y", 0) + m.get("height", 0) for m in modules]) + 20
    img = Image.new("L", (width, height), color=255)
    draw = ImageDraw.Draw(img)

    # Add page name in upper corner if provided
    if page_name:
        try:
            font = ImageFont.truetype("arial.ttf", 20)
        except:
            font = ImageFont.load_default()
        draw.text((10, 10), page_name, fill=0, font=font)

    def get_max_font(text, w, h):
        """Fit text inside box width and height"""
        font_size = min(max_font, int(h * 0.5))  # start with half height
        while font_size >= min_font:
            try:
                font = ImageFont.truetype("arial.ttf", font_size)
            except:
                font = ImageFont.load_default()
                break
            # Use textbbox to measure text size
            bbox = draw.textbbox((0, 0), text, font=font)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            if tw + 10 <= w and th + 4 <= h:  # padding
                return font
            font_size -= 1
        return font

    for module in modules:
        name = module.get("name", "Module")
        x = module.get("x", 20)
        y = module.get("y", 20)
        w = max(module.get("width", 300), 1)
        h = max(module.get("height", 50), 1)
        cols = max(module.get("columns", 1), 1)

        if cols <= 1:
            font = get_max_font(name, w, h)
            x1, y1 = x + w, y + h
            draw.rectangle([x, y, x1, y1], outline=0, width=2)
            bbox = draw.textbbox((0, 0), name, font=font)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            draw.text((x + (w-tw)//2, y + (h-th)//2), name, fill=0, font=font)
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
                font = get_max_font(text, col_width, h)
                bbox = draw.textbbox((0, 0), text, font=font)
                tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
                draw.text((cx0 + (col_width-tw)//2, cy0 + (h-th)//2), text, fill=0, font=font)

    filepath = os.path.join(save_dir, filename)
    img.save(filepath)
    print(f"[✓] Wireframe saved at: {filepath}")


if __name__ == "__main__":
    site = "MakeMyTrip.com"  # change to any site
    page_list_text = get_page_list(site)
    print("GPT Page List:\n", page_list_text)
    
    try:
        page_list = json.loads(page_list_text)
    except:
        print("[-] Failed to parse page list JSON. Exiting.")
        exit()

    for i, page in enumerate(page_list):
        print(f"\nGenerating wireframe for {page}...")
        visual_map_text = get_visual_map(site, page)
        print(f"GPT Visual Map for {page}:\n", visual_map_text)
        safe_page_name = re.sub(r'[^a-zA-Z0-9_-]', '_', page.lower())
        filename = f"wireframe_{i+1}_{safe_page_name}.png"  # Unique filename with index
        draw_wireframe_from_map(visual_map_text, filename=filename, page_name=page)