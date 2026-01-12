# export.py
import os
import pdfkit
from flask import make_response
import base64

# Check if wkhtmltopdf exists at given path
def wkhtmltopdf_installed(path_wkhtmltopdf=r"C:/Program Files/wkhtmltopdf/bin/wkhtmltopdf.exe"):
    """
    Check if wkhtmltopdf executable exists.
    """
    return os.path.isfile(path_wkhtmltopdf)

# Convert logo to base64
def get_logo_base64():
    """
    Convert logo.png to base64 string for embedding in HTML
    """
    try:
        logo_path = os.path.join(os.path.dirname(__file__), 'static', 'images', 'logo.png')
        with open(logo_path, 'rb') as logo_file:
            logo_data = logo_file.read()
            logo_base64 = base64.b64encode(logo_data).decode('utf-8')
            return f"data:image/png;base64,{logo_base64}"
    except Exception as e:
        print(f"Logo loading error: {e}")
        return None

# Export HTML to PDF
def export_html_to_pdf(html_content, filename="document.pdf"):
    """
    Convert HTML content to PDF and prepare it as Flask response to download.
    """
    # Windows path to wkhtmltopdf.exe
    path_wkhtmltopdf = r"C:/Program Files/wkhtmltopdf/bin/wkhtmltopdf.exe"

    # Verify installation
    if not wkhtmltopdf_installed(path_wkhtmltopdf):
        return make_response("Error: wkhtmltopdf is not installed or path is incorrect.", 500)

    try:
        # Configure pdfkit
        config = pdfkit.configuration(wkhtmltopdf=path_wkhtmltopdf)
        
        # Get logo as base64
        logo_base64 = get_logo_base64()

        # Add Geega Tech logo watermark to HTML content
        watermarked_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>Document</title>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    margin: 0;
                    padding: 20px;
                    position: relative;
                }}
                
                /* Geega Tech Logo Watermark */
                .watermark {{
                    position: fixed;
                    top: 50%;
                    left: 50%;
                    transform: translate(-50%, -50%) rotate(-45deg);
                    z-index: -1;
                    pointer-events: none;
                    opacity: 0.15;
                }}
                
                .watermark-logo {{
                    width: 200px;
                    height: auto;
                    filter: grayscale(100%) opacity(0.4);
                }}
                
                .watermark-text {{
                    font-size: 48px;
                    font-weight: bold;
                    color: #3498db;
                    text-align: center;
                    margin-top: 10px;
                    font-family: Arial, sans-serif;
                    letter-spacing: 4px;
                }}
                
                /* Print styles for watermark */
                @media print {{
                    .watermark {{
                        position: fixed;
                        top: 50%;
                        left: 50%;
                        transform: translate(-50%, -50%) rotate(-45deg);
                        z-index: -1;
                        opacity: 0.2;
                    }}
                    
                    .watermark-logo {{
                        width: 150px;
                        height: auto;
                        filter: grayscale(100%) opacity(0.5);
                    }}
                    
                    .watermark-text {{
                        font-size: 36px;
                        color: #3498db;
                        opacity: 0.3;
                    }}
                }}
                
                /* Content styling */
                .content {{
                    position: relative;
                    z-index: 1;
                }}
                
                h1, h2, h3 {{
                    color: #2c3e50;
                    margin-top: 20px;
                    margin-bottom: 10px;
                }}
                
                p {{
                    margin-bottom: 15px;
                    text-align: justify;
                }}
                
                .header {{
                    text-align: center;
                    margin-bottom: 30px;
                    padding-bottom: 20px;
                    border-bottom: 2px solid #3498db;
                }}
                
                .footer {{
                    text-align: center;
                    margin-top: 30px;
                    padding-top: 20px;
                    border-top: 1px solid #bdc3c7;
                    font-size: 12px;
                    color: #7f8c8d;
                }}
                
                /* Page break watermark */
                .page-break {{
                    page-break-before: always;
                }}
                
                /* Ensure watermark on every page */
                @page {{
                    @bottom-center {{
                        content: "Generated by Geega Tech";
                        font-size: 10px;
                        color: #7f8c8d;
                        opacity: 0.5;
                    }}
                }}
            </style>
        </head>
        <body>
            <!-- Geega Tech Watermark -->
            <div class="watermark">
                {f'<img src="{logo_base64}" alt="Geega Tech" class="watermark-logo">' if logo_base64 else ''}
                <div class="watermark-text">Geega Tech</div>
            </div>
            
            <!-- Document Content -->
            <div class="content">
                {html_content}
            </div>
            
            <!-- Footer -->
            <div class="footer">
                <p>Generated by Geega Tech - Professional Document Generation System</p>
                <p>© 2024 Geega Tech. All rights reserved.</p>
            </div>
        </body>
        </html>
        """
        
        # Convert HTML string to PDF bytes with watermark
        pdf = pdfkit.from_string(
            watermarked_html, 
            False, 
            configuration=config, 
            options={
                "enable-local-file-access": "",
                "encoding": "UTF-8",
                "quiet": "",
                "zoom": "1.3",
                "background": "",
                "print-media-type": "",
                "no-pdf-compression": "",
                "margin-top": "20mm",
                "margin-bottom": "20mm",
                "margin-left": "20mm",
                "margin-right": "20mm",
                "footer-center": "Generated by Geega Tech",
                "footer-font-size": "10",
                "footer-font-name": "Arial",
                "header-html": "",
                "footer-html": "",
                "enable-javascript": "",
                "javascript-delay": "1000",
                "no-stop-slow-scripts": "",
                "load-error-handling": "ignore",
                "load-media-error-handling": "ignore"
            }
        )

    except Exception as e:
        return make_response(f"PDF generation failed: {str(e)}", 500)

    # Prepare Flask response
    response = make_response(pdf)
    response.headers["Content-Type"] = "application/pdf"
    response.headers["Content-Disposition"] = f"attachment; filename={filename}"
    return response
