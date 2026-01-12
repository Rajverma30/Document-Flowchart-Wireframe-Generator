from flask import Flask, request, make_response, url_for
import pdfkit
import os

app = Flask(__name__)
def wkhtmltopdf_installed():
    wkhtmltopdf_path = os.environ.get('WKHTMLTOPDF_PATH', r'C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe')
    return os.path.isfile(wkhtmltopdf_path)

@app.route('/download_pdf', methods=['POST'])
def download_pdf():
    content = request.form.get('content')
    if not content:
        return "No content to export", 400
    if not wkhtmltopdf_installed():
        return "wkhtmltopdf not installed.", 500

    # Define the path to wkhtmltopdf executable
    wkhtmltopdf_path = os.environ.get('WKHTMLTOPDF_PATH', r'C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe')
    config = pdfkit.configuration(wkhtmltopdf=wkhtmltopdf_path)

    html_with_watermark = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <link rel="stylesheet" href="{ url_for('static', filename='watermark_style.css') }">
        <style>
        body {{ 
            font-family: Arial, sans-serif; 
            padding: 20px; 
            font-size: 20px;
            line-height: 1.6;
        }}
        pre {{ 
            white-space: pre-wrap; 
            word-wrap: break-word; 
            font-size: 20px;
        }}
    </style>

    </head>
    <body>
        <div class="watermark-container">
            <img src="{ url_for('static', filename='S:/Machine learning/GT_Doc_gen/static/images/logo.png') }"
                 class="static\images\logo.png"
                 alt="Geegatech company logo featuring stylized text and icon, set against a clean background, conveying a professional and modern tone" />
        </div>
        <pre>{content}</pre>
    </body>
    </html>
    """
    pdf = pdfkit.from_string(html_with_watermark, False, configuration=config)
    response = make_response(pdf)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'attachment; filename=document.pdf'
    return response