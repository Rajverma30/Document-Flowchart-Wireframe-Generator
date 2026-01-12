# Website-specific wireframe layouts
import json

def create_ecommerce_layout(title, description):
    """Advanced Amazon-style e-commerce wireframe with detailed UI"""
    return json.dumps({
        "type": "excalidraw", "version": 2,
        "elements": [
            # Header with delivery location
            {"id": "header", "type": "rectangle", "x": 30, "y": 30, "width": 740, "height": 65, "strokeColor": "#131921", "backgroundColor": "#131921", "roughness": 0},
            {"id": "logo", "type": "text", "x": 50, "y": 58, "text": f"{title or 'amazon'}", "fontSize": 22, "fontFamily": 1, "strokeColor": "#ff9900", "backgroundColor": "transparent"},
            {"id": "delivery", "type": "text", "x": 140, "y": 45, "text": "📍 Deliver to", "fontSize": 10, "fontFamily": 1, "strokeColor": "#cccccc", "backgroundColor": "transparent"},
            {"id": "location", "type": "text", "x": 140, "y": 58, "text": "India 110001", "fontSize": 12, "fontFamily": 1, "strokeColor": "#ffffff", "backgroundColor": "transparent"},
            
            # Advanced search with categories
            {"id": "search-category", "type": "rectangle", "x": 220, "y": 42, "width": 60, "height": 35, "strokeColor": "#e6e6e6", "backgroundColor": "#f3f3f3"},
            {"id": "category-text", "type": "text", "x": 230, "y": 57, "text": "All ▼", "fontSize": 10, "fontFamily": 1, "strokeColor": "#333", "backgroundColor": "transparent"},
            {"id": "search-bar", "type": "rectangle", "x": 280, "y": 42, "width": 280, "height": 35, "strokeColor": "#febd69", "backgroundColor": "#ffffff"},
            {"id": "search-text", "type": "text", "x": 290, "y": 57, "text": "Search Amazon.in", "fontSize": 12, "fontFamily": 1, "strokeColor": "#999", "backgroundColor": "transparent"},
            {"id": "search-btn", "type": "rectangle", "x": 560, "y": 42, "width": 45, "height": 35, "strokeColor": "#febd69", "backgroundColor": "#febd69"},
            {"id": "search-icon", "type": "text", "x": 575, "y": 57, "text": "🔍", "fontSize": 12, "fontFamily": 1, "strokeColor": "#333", "backgroundColor": "transparent"},
            
            # User account & cart
            {"id": "language", "type": "text", "x": 620, "y": 45, "text": "🇮🇳 EN", "fontSize": 10, "fontFamily": 1, "strokeColor": "#ffffff", "backgroundColor": "transparent"},
            {"id": "account", "type": "text", "x": 620, "y": 58, "text": "Account & Lists ▼", "fontSize": 10, "fontFamily": 1, "strokeColor": "#ffffff", "backgroundColor": "transparent"},
            {"id": "orders", "type": "text", "x": 680, "y": 58, "text": "Returns\n& Orders", "fontSize": 9, "fontFamily": 1, "strokeColor": "#ffffff", "backgroundColor": "transparent"},
            {"id": "cart", "type": "rectangle", "x": 720, "y": 42, "width": 40, "height": 35, "strokeColor": "#ff9900", "backgroundColor": "transparent"},
            {"id": "cart-icon", "type": "text", "x": 730, "y": 57, "text": "🛒", "fontSize": 14, "fontFamily": 1, "strokeColor": "#ffffff", "backgroundColor": "transparent"},
            {"id": "cart-count", "type": "text", "x": 745, "y": 45, "text": "0", "fontSize": 12, "fontFamily": 1, "strokeColor": "#ff9900", "backgroundColor": "transparent"},
            
            # Navigation with hamburger menu
            {"id": "nav-bar", "type": "rectangle", "x": 30, "y": 115, "width": 740, "height": 40, "strokeColor": "#232f3e", "backgroundColor": "#232f3e"},
            {"id": "hamburger", "type": "text", "x": 45, "y": 132, "text": "☰ All", "fontSize": 12, "fontFamily": 1, "strokeColor": "#ffffff", "backgroundColor": "transparent"},
            {"id": "nav-items", "type": "text", "x": 100, "y": 132, "text": "Today's Deals  Customer Service  Registry  Gift Cards  Sell", "fontSize": 11, "fontFamily": 1, "strokeColor": "#ffffff", "backgroundColor": "transparent"},
            {"id": "prime", "type": "text", "x": 650, "y": 132, "text": "Prime ⚡", "fontSize": 12, "fontFamily": 1, "strokeColor": "#00d4ff", "backgroundColor": "transparent"},
            
            # Enhanced sidebar with Prime benefits
            {"id": "sidebar", "type": "rectangle", "x": 30, "y": 175, "width": 200, "height": 280, "strokeColor": "#e7e7e7", "backgroundColor": "#fafafa", "roughness": 0},
            {"id": "prime-banner", "type": "rectangle", "x": 35, "y": 180, "width": 190, "height": 30, "strokeColor": "#00a8cc", "backgroundColor": "#e7f7ff"},
            {"id": "prime-text", "type": "text", "x": 45, "y": 195, "text": "⚡ Prime FREE Delivery", "fontSize": 11, "fontFamily": 1, "strokeColor": "#00a8cc", "backgroundColor": "transparent"},
            
            {"id": "filter-title", "type": "text", "x": 45, "y": 220, "text": "🔍 Refine by", "fontSize": 13, "fontFamily": 1, "strokeColor": "#0f1111", "backgroundColor": "transparent"},
            {"id": "dept-filter", "type": "text", "x": 45, "y": 240, "text": "Department\n▶ Electronics (12,345)\n▶ Computers (8,901)\n▶ Mobile Phones (5,432)", "fontSize": 10, "fontFamily": 1, "strokeColor": "#007185", "backgroundColor": "transparent"},
            {"id": "brand-filter", "type": "text", "x": 45, "y": 300, "text": "Brand\n☐ Apple (2,345)\n☐ Samsung (1,876)\n☐ OnePlus (987)\n☐ Sony (654)", "fontSize": 10, "fontFamily": 1, "strokeColor": "#565959", "backgroundColor": "transparent"},
            {"id": "price-filter", "type": "text", "x": 45, "y": 370, "text": "Price\n☐ Under ₹1,000\n☐ ₹1,000 - ₹5,000\n☐ ₹5,000 - ₹10,000\n☐ ₹10,000 & Above", "fontSize": 10, "fontFamily": 1, "strokeColor": "#565959", "backgroundColor": "transparent"},
            
            # Enhanced product grid with ratings & Prime
            {"id": "main-area", "type": "rectangle", "x": 250, "y": 175, "width": 520, "height": 280, "strokeColor": "#e7e7e7", "backgroundColor": "#ffffff"},
            {"id": "results-info", "type": "text", "x": 260, "y": 195, "text": "1-16 of over 10,000 results for \"smartphones\"", "fontSize": 13, "fontFamily": 1, "strokeColor": "#565959", "backgroundColor": "transparent"},
            {"id": "sort-by", "type": "text", "x": 580, "y": 195, "text": "Sort by: Featured ▼", "fontSize": 11, "fontFamily": 1, "strokeColor": "#007185", "backgroundColor": "transparent"},
            
            # Product cards with enhanced details
            {"id": "product1", "type": "rectangle", "x": 260, "y": 210, "width": 160, "height": 160, "strokeColor": "#ddd", "backgroundColor": "#ffffff"},
            {"id": "product1-img", "type": "rectangle", "x": 270, "y": 220, "width": 140, "height": 90, "strokeColor": "#e7e7e7", "backgroundColor": "#f8f8f8"},
            {"id": "product1-badge", "type": "rectangle", "x": 270, "y": 220, "width": 35, "height": 15, "strokeColor": "#cc0c39", "backgroundColor": "#cc0c39"},
            {"id": "product1-discount", "type": "text", "x": 275, "y": 228, "text": "20% off", "fontSize": 8, "fontFamily": 1, "strokeColor": "#ffffff", "backgroundColor": "transparent"},
            {"id": "product1-prime", "type": "text", "x": 270, "y": 320, "text": "⚡ Prime", "fontSize": 9, "fontFamily": 1, "strokeColor": "#00a8cc", "backgroundColor": "transparent"},
            {"id": "product1-title", "type": "text", "x": 270, "y": 335, "text": "iPhone 15 Pro Max", "fontSize": 11, "fontFamily": 1, "strokeColor": "#007185", "backgroundColor": "transparent"},
            {"id": "product1-rating", "type": "text", "x": 270, "y": 350, "text": "⭐⭐⭐⭐⭐ 4.5 (1,234)", "fontSize": 9, "fontFamily": 1, "strokeColor": "#ff9900", "backgroundColor": "transparent"},
            {"id": "product1-price", "type": "text", "x": 270, "y": 365, "text": "₹1,29,900  ₹1,59,900", "fontSize": 11, "fontFamily": 1, "strokeColor": "#b12704", "backgroundColor": "transparent"},
            
            {"id": "product2", "type": "rectangle", "x": 430, "y": 210, "width": 160, "height": 160, "strokeColor": "#ddd", "backgroundColor": "#ffffff"},
            {"id": "product2-img", "type": "rectangle", "x": 440, "y": 220, "width": 140, "height": 90, "strokeColor": "#e7e7e7", "backgroundColor": "#f8f8f8"},
            {"id": "product2-choice", "type": "rectangle", "x": 440, "y": 220, "width": 50, "height": 15, "strokeColor": "#ff9900", "backgroundColor": "#ff9900"},
            {"id": "product2-choice-text", "type": "text", "x": 445, "y": 228, "text": "Choice", "fontSize": 8, "fontFamily": 1, "strokeColor": "#ffffff", "backgroundColor": "transparent"},
            {"id": "product2-prime", "type": "text", "x": 440, "y": 320, "text": "⚡ Prime", "fontSize": 9, "fontFamily": 1, "strokeColor": "#00a8cc", "backgroundColor": "transparent"},
            {"id": "product2-title", "type": "text", "x": 440, "y": 335, "text": "Samsung Galaxy S24", "fontSize": 11, "fontFamily": 1, "strokeColor": "#007185", "backgroundColor": "transparent"},
            {"id": "product2-rating", "type": "text", "x": 440, "y": 350, "text": "⭐⭐⭐⭐☆ 4.2 (856)", "fontSize": 9, "fontFamily": 1, "strokeColor": "#ff9900", "backgroundColor": "transparent"},
            {"id": "product2-price", "type": "text", "x": 440, "y": 365, "text": "₹79,999  ₹89,999", "fontSize": 11, "fontFamily": 1, "strokeColor": "#b12704", "backgroundColor": "transparent"},
            
            {"id": "product3", "type": "rectangle", "x": 600, "y": 210, "width": 160, "height": 160, "strokeColor": "#ddd", "backgroundColor": "#ffffff"},
            {"id": "product3-img", "type": "rectangle", "x": 610, "y": 220, "width": 140, "height": 90, "strokeColor": "#e7e7e7", "backgroundColor": "#f8f8f8"},
            {"id": "product3-bestseller", "type": "rectangle", "x": 610, "y": 220, "width": 45, "height": 15, "strokeColor": "#ff9900", "backgroundColor": "#ff9900"},
            {"id": "product3-best-text", "type": "text", "x": 615, "y": 228, "text": "#1 Best", "fontSize": 8, "fontFamily": 1, "strokeColor": "#ffffff", "backgroundColor": "transparent"},
            {"id": "product3-prime", "type": "text", "x": 610, "y": 320, "text": "⚡ Prime", "fontSize": 9, "fontFamily": 1, "strokeColor": "#00a8cc", "backgroundColor": "transparent"},
            {"id": "product3-title", "type": "text", "x": 610, "y": 335, "text": "OnePlus 12", "fontSize": 11, "fontFamily": 1, "strokeColor": "#007185", "backgroundColor": "transparent"},
            {"id": "product3-rating", "type": "text", "x": 610, "y": 350, "text": "⭐⭐⭐⭐⭐ 4.7 (2,103)", "fontSize": 9, "fontFamily": 1, "strokeColor": "#ff9900", "backgroundColor": "transparent"},
            {"id": "product3-price", "type": "text", "x": 610, "y": 365, "text": "₹64,999  ₹69,999", "fontSize": 11, "fontFamily": 1, "strokeColor": "#b12704", "backgroundColor": "transparent"},
            
            # Enhanced footer with multiple sections
            {"id": "footer", "type": "rectangle", "x": 30, "y": 475, "width": 740, "height": 35, "strokeColor": "#232f3e", "backgroundColor": "#232f3e"},
            {"id": "footer-links", "type": "text", "x": 50, "y": 490, "text": f" 2024 {title or 'Amazon'}.com Inc. | Conditions of Use | Privacy Notice | Your Ads Privacy Choices", "fontSize": 9, "fontFamily": 1, "strokeColor": "#dddddd", "backgroundColor": "transparent"}
        ],
        "appState": {"viewBackgroundColor": "#ffffff"}
    })

def create_social_layout(title, description):
    """Social media wireframe with feed and sidebar - NO OVERLAPPING"""
    return json.dumps({
        "type": "excalidraw", "version": 2,
        "elements": [
            # Header
            {"id": "header", "type": "rectangle", "x": 30, "y": 30, "width": 740, "height": 70, "strokeColor": "#4267b2", "backgroundColor": "#4267b2"},
            {"id": "logo", "type": "text", "x": 50, "y": 60, "text": f"{title or 'SocialNet'}", "fontSize": 20, "fontFamily": 1, "strokeColor": "#fff", "backgroundColor": "transparent"},
            {"id": "profile", "type": "rectangle", "x": 600, "y": 40, "width": 100, "height": 40, "strokeColor": "#fff", "backgroundColor": "transparent"},
            {"id": "profile-text", "type": "text", "x": 620, "y": 57, "text": "Profile", "fontSize": 12, "fontFamily": 1, "strokeColor": "#fff", "backgroundColor": "transparent"},
            
            # Left Sidebar
            {"id": "left-sidebar", "type": "rectangle", "x": 30, "y": 120, "width": 160, "height": 350, "strokeColor": "#e0e0e0", "backgroundColor": "#f0f2f5"},
            {"id": "nav-title", "type": "text", "x": 40, "y": 140, "text": "Navigation", "fontSize": 14, "fontFamily": 1, "strokeColor": "#333", "backgroundColor": "transparent"},
            {"id": "nav-menu", "type": "text", "x": 40, "y": 160, "text": "News Feed\nFriends\nGroups\nPages", "fontSize": 11, "fontFamily": 1, "strokeColor": "#666", "backgroundColor": "transparent"},
            
            # Main Feed
            {"id": "feed", "type": "rectangle", "x": 210, "y": 120, "width": 360, "height": 350, "strokeColor": "#e0e0e0", "backgroundColor": "#fff"},
            {"id": "create-post", "type": "text", "x": 220, "y": 140, "text": "What's on your mind?", "fontSize": 14, "fontFamily": 1, "strokeColor": "#666", "backgroundColor": "transparent"},
            {"id": "posts", "type": "text", "x": 220, "y": 170, "text": "Post 1: User shared a photo\n15 comments, 42 likes\n\nPost 2: User updated status\n8 comments, 23 likes", "fontSize": 11, "fontFamily": 1, "strokeColor": "#333", "backgroundColor": "transparent"},
            
            # Right Sidebar
            {"id": "right-sidebar", "type": "rectangle", "x": 590, "y": 120, "width": 180, "height": 350, "strokeColor": "#e0e0e0", "backgroundColor": "#f0f2f5"},
            {"id": "suggestions-title", "type": "text", "x": 600, "y": 140, "text": "Suggestions", "fontSize": 14, "fontFamily": 1, "strokeColor": "#333", "backgroundColor": "transparent"},
            {"id": "suggestions", "type": "text", "x": 600, "y": 160, "text": "Friend Requests\nPeople You May Know\nTrending Topics", "fontSize": 11, "fontFamily": 1, "strokeColor": "#666", "backgroundColor": "transparent"},
            
            # Footer
            {"id": "footer", "type": "rectangle", "x": 30, "y": 490, "width": 740, "height": 40, "strokeColor": "#333", "backgroundColor": "#333"},
            {"id": "footer-text", "type": "text", "x": 40, "y": 507, "text": f" 2024 {title or 'SocialNet'} | Privacy | Terms", "fontSize": 10, "fontFamily": 1, "strokeColor": "#fff", "backgroundColor": "transparent"}
        ],
        "appState": {"viewBackgroundColor": "#ffffff"}
    })

def create_tech_layout(title, description):
    """Advanced GitHub-style wireframe with detailed UI components"""
    return json.dumps({
        "type": "excalidraw", "version": 2,
        "elements": [
            # Header with gradient effect
            {"id": "header", "type": "rectangle", "x": 30, "y": 30, "width": 740, "height": 60, "strokeColor": "#0d1117", "backgroundColor": "#0d1117", "roughness": 0},
            {"id": "header-border", "type": "rectangle", "x": 30, "y": 88, "width": 740, "height": 2, "strokeColor": "#30363d", "backgroundColor": "#30363d"},
            
            # Logo with icon
            {"id": "logo-icon", "type": "ellipse", "x": 45, "y": 45, "width": 20, "height": 20, "strokeColor": "#f0f6fc", "backgroundColor": "#f0f6fc"},
            {"id": "logo", "type": "text", "x": 75, "y": 55, "text": f"{title or 'GitHub'}", "fontSize": 18, "fontFamily": 1, "strokeColor": "#f0f6fc", "backgroundColor": "transparent"},
            
            # Advanced search with icon
            {"id": "search-container", "type": "rectangle", "x": 280, "y": 40, "width": 300, "height": 35, "strokeColor": "#30363d", "backgroundColor": "#21262d", "roughness": 0},
            {"id": "search-icon", "type": "text", "x": 290, "y": 55, "text": "🔍", "fontSize": 12, "fontFamily": 1, "strokeColor": "#8b949e", "backgroundColor": "transparent"},
            {"id": "search-text", "type": "text", "x": 310, "y": 55, "text": "Search or jump to...", "fontSize": 11, "fontFamily": 1, "strokeColor": "#8b949e", "backgroundColor": "transparent"},
            
            # User profile with avatar
            {"id": "notifications", "type": "ellipse", "x": 600, "y": 45, "width": 25, "height": 25, "strokeColor": "#30363d", "backgroundColor": "#21262d"},
            {"id": "notif-icon", "type": "text", "x": 608, "y": 60, "text": "🔔", "fontSize": 10, "fontFamily": 1, "strokeColor": "#f0f6fc", "backgroundColor": "transparent"},
            {"id": "plus-btn", "type": "rectangle", "x": 640, "y": 45, "width": 30, "height": 25, "strokeColor": "#30363d", "backgroundColor": "#238636"},
            {"id": "plus-text", "type": "text", "x": 650, "y": 60, "text": "+", "fontSize": 14, "fontFamily": 1, "strokeColor": "#ffffff", "backgroundColor": "transparent"},
            {"id": "avatar", "type": "ellipse", "x": 685, "y": 45, "width": 25, "height": 25, "strokeColor": "#30363d", "backgroundColor": "#58a6ff"},
            {"id": "avatar-text", "type": "text", "x": 693, "y": 60, "text": "👤", "fontSize": 10, "fontFamily": 1, "strokeColor": "#ffffff", "backgroundColor": "transparent"},
            
            # Navigation with active state
            {"id": "nav-bg", "type": "rectangle", "x": 30, "y": 110, "width": 740, "height": 45, "strokeColor": "#21262d", "backgroundColor": "#0d1117"},
            {"id": "nav-active", "type": "rectangle", "x": 45, "y": 125, "width": 90, "height": 25, "strokeColor": "#fd7e14", "backgroundColor": "transparent"},
            {"id": "nav-active-line", "type": "rectangle", "x": 45, "y": 150, "width": 90, "height": 2, "strokeColor": "#fd7e14", "backgroundColor": "#fd7e14"},
            {"id": "tabs", "type": "text", "x": 50, "y": 135, "text": "📚 Overview    📁 Repositories    📦 Packages    ⭐ Stars", "fontSize": 12, "fontFamily": 1, "strokeColor": "#f0f6fc", "backgroundColor": "transparent"},
            
            # Enhanced sidebar with stats
            {"id": "sidebar", "type": "rectangle", "x": 30, "y": 175, "width": 220, "height": 250, "strokeColor": "#30363d", "backgroundColor": "#161b22", "roughness": 0},
            {"id": "sidebar-header", "type": "rectangle", "x": 35, "y": 180, "width": 210, "height": 30, "strokeColor": "#21262d", "backgroundColor": "#21262d"},
            {"id": "repo-title", "type": "text", "x": 45, "y": 195, "text": "📁 Popular repositories", "fontSize": 12, "fontFamily": 1, "strokeColor": "#f0f6fc", "backgroundColor": "transparent"},
            
            # Repository cards with details
            {"id": "repo1", "type": "rectangle", "x": 40, "y": 220, "width": 200, "height": 45, "strokeColor": "#30363d", "backgroundColor": "#0d1117"},
            {"id": "repo1-name", "type": "text", "x": 50, "y": 235, "text": "🚀 awesome-project", "fontSize": 11, "fontFamily": 1, "strokeColor": "#58a6ff", "backgroundColor": "transparent"},
            {"id": "repo1-desc", "type": "text", "x": 50, "y": 250, "text": "⭐ 1.2k  🍴 234  Python", "fontSize": 9, "fontFamily": 1, "strokeColor": "#8b949e", "backgroundColor": "transparent"},
            
            {"id": "repo2", "type": "rectangle", "x": 40, "y": 275, "width": 200, "height": 45, "strokeColor": "#30363d", "backgroundColor": "#0d1117"},
            {"id": "repo2-name", "type": "text", "x": 50, "y": 290, "text": "🔥 web-framework", "fontSize": 11, "fontFamily": 1, "strokeColor": "#58a6ff", "backgroundColor": "transparent"},
            {"id": "repo2-desc", "type": "text", "x": 50, "y": 305, "text": "⭐ 856  🍴 127  JavaScript", "fontSize": 9, "fontFamily": 1, "strokeColor": "#8b949e", "backgroundColor": "transparent"},
            
            # Enhanced main content with code preview
            {"id": "main-content", "type": "rectangle", "x": 270, "y": 175, "width": 500, "height": 250, "strokeColor": "#30363d", "backgroundColor": "#0d1117", "roughness": 0},
            {"id": "breadcrumb", "type": "text", "x": 285, "y": 195, "text": f"{title or 'octocat'} / hello-world", "fontSize": 14, "fontFamily": 1, "strokeColor": "#8b949e", "backgroundColor": "transparent"},
            
            # Action buttons
            {"id": "watch-btn", "type": "rectangle", "x": 285, "y": 205, "width": 60, "height": 25, "strokeColor": "#30363d", "backgroundColor": "#21262d"},
            {"id": "watch-text", "type": "text", "x": 295, "y": 218, "text": "👁 Watch", "fontSize": 9, "fontFamily": 1, "strokeColor": "#f0f6fc", "backgroundColor": "transparent"},
            {"id": "fork-btn", "type": "rectangle", "x": 355, "y": 205, "width": 60, "height": 25, "strokeColor": "#30363d", "backgroundColor": "#21262d"},
            {"id": "fork-text", "type": "text", "x": 365, "y": 218, "text": "🍴 Fork", "fontSize": 9, "fontFamily": 1, "strokeColor": "#f0f6fc", "backgroundColor": "transparent"},
            {"id": "star-btn", "type": "rectangle", "x": 425, "y": 205, "width": 60, "height": 25, "strokeColor": "#30363d", "backgroundColor": "#21262d"},
            {"id": "star-text", "type": "text", "x": 435, "y": 218, "text": "⭐ Star", "fontSize": 9, "fontFamily": 1, "strokeColor": "#f0f6fc", "backgroundColor": "transparent"},
            
            # File browser with icons
            {"id": "file-header", "type": "rectangle", "x": 280, "y": 240, "width": 480, "height": 25, "strokeColor": "#21262d", "backgroundColor": "#21262d"},
            {"id": "file-count", "type": "text", "x": 290, "y": 252, "text": "📁 12 files  •  Last commit 2 hours ago", "fontSize": 10, "fontFamily": 1, "strokeColor": "#8b949e", "backgroundColor": "transparent"},
            
            {"id": "file-list", "type": "text", "x": 290, "y": 280, "text": "📁 .github/\n📁 src/\n📁 tests/\n📄 README.md\n📄 package.json\n📄 .gitignore", "fontSize": 10, "fontFamily": 1, "strokeColor": "#f0f6fc", "backgroundColor": "transparent"},
            
            # Commit info
            {"id": "commit-info", "type": "text", "x": 500, "y": 280, "text": "Initial commit\n2 hours ago\nby @developer", "fontSize": 9, "fontFamily": 1, "strokeColor": "#8b949e", "backgroundColor": "transparent"},
            
            # Enhanced footer with links
            {"id": "footer", "type": "rectangle", "x": 30, "y": 445, "width": 740, "height": 30, "strokeColor": "#21262d", "backgroundColor": "#0d1117"},
            {"id": "footer-links", "type": "text", "x": 50, "y": 458, "text": f"© 2024 {title or 'GitHub'} Inc. • Terms • Privacy • Security • Status • Docs • Contact", "fontSize": 8, "fontFamily": 1, "strokeColor": "#8b949e", "backgroundColor": "transparent"}
        ],
        "appState": {"viewBackgroundColor": "#0d1117"}
    })

def create_streaming_layout(title, description):
    """Streaming platform wireframe like Netflix - NO OVERLAPPING"""
    return json.dumps({
        "type": "excalidraw", "version": 2,
        "elements": [
            # Header
            {"id": "header", "type": "rectangle", "x": 30, "y": 30, "width": 740, "height": 70, "strokeColor": "#e50914", "backgroundColor": "#e50914"},
            {"id": "logo", "type": "text", "x": 50, "y": 60, "text": f"{title or 'StreamFlix'}", "fontSize": 18, "fontFamily": 1, "strokeColor": "#fff", "backgroundColor": "transparent"},
            {"id": "search", "type": "rectangle", "x": 500, "y": 40, "width": 120, "height": 40, "strokeColor": "#333", "backgroundColor": "#333"},
            {"id": "search-text", "type": "text", "x": 510, "y": 57, "text": "Search", "fontSize": 12, "fontFamily": 1, "strokeColor": "#fff", "backgroundColor": "transparent"},
            {"id": "profile", "type": "rectangle", "x": 640, "y": 40, "width": 80, "height": 40, "strokeColor": "#666", "backgroundColor": "#666"},
            {"id": "profile-text", "type": "text", "x": 650, "y": 57, "text": "Profile", "fontSize": 12, "fontFamily": 1, "strokeColor": "#fff", "backgroundColor": "transparent"},
            
            # Hero Section
            {"id": "hero", "type": "rectangle", "x": 30, "y": 120, "width": 740, "height": 150, "strokeColor": "#333", "backgroundColor": "#000"},
            {"id": "hero-text", "type": "text", "x": 50, "y": 170, "text": "Featured Content", "fontSize": 20, "fontFamily": 1, "strokeColor": "#fff", "backgroundColor": "transparent"},
            {"id": "watch-btn", "type": "text", "x": 50, "y": 200, "text": "▶️ Watch Now", "fontSize": 16, "fontFamily": 1, "strokeColor": "#fff", "backgroundColor": "transparent"},
            
            # Categories Section
            {"id": "categories-title", "type": "text", "x": 50, "y": 300, "text": "Trending Now", "fontSize": 16, "fontFamily": 1, "strokeColor": "#333", "backgroundColor": "transparent"},
            {"id": "thumbnails", "type": "rectangle", "x": 30, "y": 320, "width": 740, "height": 120, "strokeColor": "#ddd", "backgroundColor": "#f5f5f5"},
            {"id": "thumb-grid", "type": "text", "x": 50, "y": 350, "text": "Movie 1    Movie 2    Movie 3    Movie 4    Movie 5", "fontSize": 12, "fontFamily": 1, "strokeColor": "#333", "backgroundColor": "transparent"},
            
            # Footer
            {"id": "footer", "type": "rectangle", "x": 30, "y": 460, "width": 740, "height": 40, "strokeColor": "#333", "backgroundColor": "#333"},
            {"id": "footer-text", "type": "text", "x": 40, "y": 477, "text": f"© 2024 {title or 'StreamFlix'} | Terms | Privacy", "fontSize": 10, "fontFamily": 1, "strokeColor": "#fff", "backgroundColor": "transparent"}
        ],
        "appState": {"viewBackgroundColor": "#ffffff"}
    })

def create_blog_layout(title, description):
    """Blog wireframe with articles and sidebar"""
    return json.dumps({
        "type": "excalidraw", "version": 2,
        "elements": [
            # Header
            {"id": "header", "type": "rectangle", "x": 30, "y": 30, "width": 740, "height": 80, "strokeColor": "#2c3e50", "backgroundColor": "#fff"},
            {"id": "logo", "type": "text", "x": 50, "y": 65, "text": f"{title or 'BlogSite'}", "fontSize": 24, "fontFamily": 1, "strokeColor": "#2c3e50", "backgroundColor": "transparent"},
            {"id": "nav", "type": "text", "x": 500, "y": 65, "text": "Home  About  Categories  Contact", "fontSize": 16, "fontFamily": 1, "strokeColor": "#666", "backgroundColor": "transparent"},
            
            # Main Content
            {"id": "main", "type": "rectangle", "x": 30, "y": 130, "width": 500, "height": 420, "strokeColor": "#ddd", "backgroundColor": "#fff"},
            {"id": "article-title", "type": "text", "x": 50, "y": 160, "text": "📝 Latest Articles", "fontSize": 20, "fontFamily": 1, "strokeColor": "#2c3e50", "backgroundColor": "transparent"},
            {"id": "articles", "type": "text", "x": 50, "y": 200, "text": "Article Title 1\nBrief description of the article content...\n\nArticle Title 2\nAnother interesting article preview...", "fontSize": 14, "fontFamily": 1, "strokeColor": "#333", "backgroundColor": "transparent"},
            
            # Sidebar
            {"id": "sidebar", "type": "rectangle", "x": 550, "y": 130, "width": 220, "height": 420, "strokeColor": "#ddd", "backgroundColor": "#f8f9fa"},
            {"id": "sidebar-content", "type": "text", "x": 570, "y": 160, "text": "📂 Categories\n• Technology\n• Lifestyle\n• Travel\n\n📰 Recent Posts\n• Post 1\n• Post 2\n• Post 3", "fontSize": 12, "fontFamily": 1, "strokeColor": "#666", "backgroundColor": "transparent"}
        ],
        "appState": {"viewBackgroundColor": "#ffffff"}
    })

def create_dashboard_layout(title, description):
    """Dashboard wireframe with sidebar and widgets"""
    return json.dumps({
        "type": "excalidraw", "version": 2,
        "elements": [
            # Header
            {"id": "header", "type": "rectangle", "x": 30, "y": 30, "width": 740, "height": 80, "strokeColor": "#1976d2", "backgroundColor": "#1976d2"},
            {"id": "logo", "type": "text", "x": 50, "y": 65, "text": f"{title or 'Dashboard'}", "fontSize": 24, "fontFamily": 1, "strokeColor": "#fff", "backgroundColor": "transparent"},
            {"id": "user", "type": "text", "x": 600, "y": 65, "text": "👤 Admin User", "fontSize": 16, "fontFamily": 1, "strokeColor": "#fff", "backgroundColor": "transparent"},
            
            # Sidebar Navigation
            {"id": "sidebar", "type": "rectangle", "x": 30, "y": 130, "width": 200, "height": 420, "strokeColor": "#37474f", "backgroundColor": "#37474f"},
            {"id": "nav-menu", "type": "text", "x": 50, "y": 160, "text": "📊 Dashboard\n📈 Analytics\n👥 Users\n⚙️ Settings\n📋 Reports", "fontSize": 14, "fontFamily": 1, "strokeColor": "#fff", "backgroundColor": "transparent"},
            
            # Main Content with Widgets
            {"id": "main-content", "type": "rectangle", "x": 250, "y": 130, "width": 520, "height": 420, "strokeColor": "#e0e0e0", "backgroundColor": "#f5f5f5"},
            {"id": "widgets", "type": "text", "x": 270, "y": 160, "text": "📊 Analytics Overview\n\n[Chart 1] [Chart 2]\n[Widget 1] [Widget 2]\n[Data Table]", "fontSize": 16, "fontFamily": 1, "strokeColor": "#333", "backgroundColor": "transparent"}
        ],
        "appState": {"viewBackgroundColor": "#ffffff"}
    })

def create_portfolio_layout(title, description):
    """Portfolio wireframe with gallery"""
    return json.dumps({
        "type": "excalidraw", "version": 2,
        "elements": [
            # Header
            {"id": "header", "type": "rectangle", "x": 30, "y": 30, "width": 740, "height": 80, "strokeColor": "#6a1b9a", "backgroundColor": "#6a1b9a"},
            {"id": "logo", "type": "text", "x": 50, "y": 65, "text": f"{title or 'Portfolio'}", "fontSize": 24, "fontFamily": 1, "strokeColor": "#fff", "backgroundColor": "transparent"},
            {"id": "nav", "type": "text", "x": 500, "y": 65, "text": "Home  Gallery  About  Contact", "fontSize": 16, "fontFamily": 1, "strokeColor": "#fff", "backgroundColor": "transparent"},
            
            # Hero Section
            {"id": "hero", "type": "rectangle", "x": 30, "y": 130, "width": 740, "height": 150, "strokeColor": "#ddd", "backgroundColor": "#f5f5f5"},
            {"id": "hero-text", "type": "text", "x": 50, "y": 190, "text": f"Welcome to {title or 'My Portfolio'}\nCreative Designer & Developer", "fontSize": 20, "fontFamily": 1, "strokeColor": "#333", "backgroundColor": "transparent"},
            
            # Gallery Grid
            {"id": "gallery", "type": "rectangle", "x": 30, "y": 300, "width": 740, "height": 250, "strokeColor": "#ddd", "backgroundColor": "#fff"},
            {"id": "gallery-title", "type": "text", "x": 50, "y": 330, "text": "🎨 My Work", "fontSize": 18, "fontFamily": 1, "strokeColor": "#333", "backgroundColor": "transparent"},
            {"id": "gallery-grid", "type": "text", "x": 50, "y": 360, "text": "[Project 1] [Project 2] [Project 3]\n[Project 4] [Project 5] [Project 6]", "fontSize": 16, "fontFamily": 1, "strokeColor": "#333", "backgroundColor": "transparent"}
        ],
        "appState": {"viewBackgroundColor": "#ffffff"}
    })

def create_banking_layout(title, description):
    """Banking wireframe with account info"""
    return json.dumps({
        "type": "excalidraw", "version": 2,
        "elements": [
            # Header
            {"id": "header", "type": "rectangle", "x": 30, "y": 30, "width": 740, "height": 80, "strokeColor": "#1565c0", "backgroundColor": "#1565c0"},
            {"id": "logo", "type": "text", "x": 50, "y": 65, "text": f"{title or 'SecureBank'}", "fontSize": 24, "fontFamily": 1, "strokeColor": "#fff", "backgroundColor": "transparent"},
            {"id": "logout", "type": "text", "x": 650, "y": 65, "text": "🔒 Logout", "fontSize": 16, "fontFamily": 1, "strokeColor": "#fff", "backgroundColor": "transparent"},
            
            # Account Summary
            {"id": "summary", "type": "rectangle", "x": 30, "y": 130, "width": 740, "height": 100, "strokeColor": "#e0e0e0", "backgroundColor": "#e3f2fd"},
            {"id": "balance", "type": "text", "x": 50, "y": 160, "text": "💰 Account Balance: $12,345.67\n📊 Available Credit: $5,000.00", "fontSize": 18, "fontFamily": 1, "strokeColor": "#1565c0", "backgroundColor": "transparent"},
            
            # Quick Actions
            {"id": "actions", "type": "rectangle", "x": 30, "y": 250, "width": 360, "height": 300, "strokeColor": "#e0e0e0", "backgroundColor": "#fff"},
            {"id": "actions-title", "type": "text", "x": 50, "y": 280, "text": "⚡ Quick Actions", "fontSize": 18, "fontFamily": 1, "strokeColor": "#333", "backgroundColor": "transparent"},
            {"id": "action-buttons", "type": "text", "x": 50, "y": 310, "text": "💸 Transfer Money\n💳 Pay Bills\n📱 Mobile Deposit\n📊 View Statements", "fontSize": 16, "fontFamily": 1, "strokeColor": "#333", "backgroundColor": "transparent"},
            
            # Recent Transactions
            {"id": "transactions", "type": "rectangle", "x": 410, "y": 250, "width": 360, "height": 300, "strokeColor": "#e0e0e0", "backgroundColor": "#fff"},
            {"id": "trans-title", "type": "text", "x": 430, "y": 280, "text": "📋 Recent Transactions", "fontSize": 18, "fontFamily": 1, "strokeColor": "#333", "backgroundColor": "transparent"},
            {"id": "trans-list", "type": "text", "x": 430, "y": 310, "text": "• Grocery Store -$85.32\n• Salary Deposit +$3,200.00\n• Electric Bill -$120.45", "fontSize": 14, "fontFamily": 1, "strokeColor": "#333", "backgroundColor": "transparent"}
        ],
        "appState": {"viewBackgroundColor": "#ffffff"}
    })

def create_education_layout(title, description):
    """Educational platform wireframe like Coursera/Khan Academy"""
    return json.dumps({
        "type": "excalidraw", "version": 2,
        "elements": [
            # Header - Educational Theme
            {"id": "header", "type": "rectangle", "x": 30, "y": 30, "width": 740, "height": 60, "strokeColor": "#1565c0", "backgroundColor": "#1565c0"},
            {"id": "logo", "type": "text", "x": 50, "y": 55, "text": f"{title or 'EduLearn'}", "fontSize": 18, "fontFamily": 1, "strokeColor": "#ffffff", "backgroundColor": "transparent"},
            {"id": "nav-menu", "type": "text", "x": 200, "y": 55, "text": "📚 Courses    🎓 Programs    👨‍🎓 Students    📊 Progress", "fontSize": 12, "fontFamily": 1, "strokeColor": "#ffffff", "backgroundColor": "transparent"},
            {"id": "search-edu", "type": "rectangle", "x": 500, "y": 40, "width": 180, "height": 35, "strokeColor": "#42a5f5", "backgroundColor": "#ffffff"},
            {"id": "search-edu-text", "type": "text", "x": 510, "y": 55, "text": "Search courses...", "fontSize": 11, "fontFamily": 1, "strokeColor": "#999", "backgroundColor": "transparent"},
            {"id": "profile-edu", "type": "rectangle", "x": 700, "y": 40, "width": 60, "height": 35, "strokeColor": "#42a5f5", "backgroundColor": "#42a5f5"},
            {"id": "profile-edu-text", "type": "text", "x": 715, "y": 55, "text": "Login", "fontSize": 11, "fontFamily": 1, "strokeColor": "#ffffff", "backgroundColor": "transparent"},
            
            # Hero Section - Course Banner
            {"id": "hero-banner", "type": "rectangle", "x": 30, "y": 110, "width": 740, "height": 100, "strokeColor": "#e3f2fd", "backgroundColor": "#e3f2fd"},
            {"id": "hero-title", "type": "text", "x": 50, "y": 140, "text": f"Learn with {title or 'EduLearn'} - Transform Your Future", "fontSize": 20, "fontFamily": 1, "strokeColor": "#1565c0", "backgroundColor": "transparent"},
            {"id": "hero-subtitle", "type": "text", "x": 50, "y": 165, "text": "Access thousands of courses from world-class instructors", "fontSize": 13, "fontFamily": 1, "strokeColor": "#424242", "backgroundColor": "transparent"},
            {"id": "cta-button", "type": "rectangle", "x": 50, "y": 180, "width": 140, "height": 25, "strokeColor": "#ff7043", "backgroundColor": "#ff7043"},
            {"id": "cta-text", "type": "text", "x": 80, "y": 190, "text": "Start Learning", "fontSize": 11, "fontFamily": 1, "strokeColor": "#ffffff", "backgroundColor": "transparent"},
            
            # Course Categories
            {"id": "categories", "type": "rectangle", "x": 30, "y": 230, "width": 740, "height": 40, "strokeColor": "#f5f5f5", "backgroundColor": "#f5f5f5"},
            {"id": "cat-text", "type": "text", "x": 50, "y": 247, "text": "💻 Programming    🎨 Design    📈 Business    🔬 Science    📝 Writing    🎵 Music", "fontSize": 12, "fontFamily": 1, "strokeColor": "#424242", "backgroundColor": "transparent"},
            
            # Main Content - Course Grid
            {"id": "main-content", "type": "rectangle", "x": 30, "y": 290, "width": 740, "height": 140, "strokeColor": "#e0e0e0", "backgroundColor": "#ffffff"},
            {"id": "section-title", "type": "text", "x": 50, "y": 305, "text": "Popular Courses", "fontSize": 14, "fontFamily": 1, "strokeColor": "#1565c0", "backgroundColor": "transparent"},
            
            # Course Cards - Fixed Spacing
            {"id": "course1", "type": "rectangle", "x": 50, "y": 330, "width": 200, "height": 100, "strokeColor": "#e0e0e0", "backgroundColor": "#ffffff"},
            {"id": "course1-img", "type": "rectangle", "x": 60, "y": 340, "width": 180, "height": 50, "strokeColor": "#bbdefb", "backgroundColor": "#bbdefb"},
            {"id": "course1-title", "type": "text", "x": 60, "y": 400, "text": "Python Programming", "fontSize": 11, "fontFamily": 1, "strokeColor": "#1565c0", "backgroundColor": "transparent"},
            {"id": "course1-info", "type": "text", "x": 60, "y": 415, "text": "⭐ 4.8 • 12,345 students", "fontSize": 9, "fontFamily": 1, "strokeColor": "#666", "backgroundColor": "transparent"},
            
            {"id": "course2", "type": "rectangle", "x": 270, "y": 330, "width": 200, "height": 100, "strokeColor": "#e0e0e0", "backgroundColor": "#ffffff"},
            {"id": "course2-img", "type": "rectangle", "x": 280, "y": 340, "width": 180, "height": 50, "strokeColor": "#c8e6c9", "backgroundColor": "#c8e6c9"},
            {"id": "course2-title", "type": "text", "x": 280, "y": 400, "text": "Web Development", "fontSize": 11, "fontFamily": 1, "strokeColor": "#1565c0", "backgroundColor": "transparent"},
            {"id": "course2-info", "type": "text", "x": 280, "y": 415, "text": "⭐ 4.9 • 8,976 students", "fontSize": 9, "fontFamily": 1, "strokeColor": "#666", "backgroundColor": "transparent"},
            
            {"id": "course3", "type": "rectangle", "x": 490, "y": 330, "width": 200, "height": 100, "strokeColor": "#e0e0e0", "backgroundColor": "#ffffff"},
            {"id": "course3-img", "type": "rectangle", "x": 500, "y": 340, "width": 180, "height": 50, "strokeColor": "#ffcdd2", "backgroundColor": "#ffcdd2"},
            {"id": "course3-title", "type": "text", "x": 500, "y": 400, "text": "Data Science", "fontSize": 11, "fontFamily": 1, "strokeColor": "#1565c0", "backgroundColor": "transparent"},
            {"id": "course3-info", "type": "text", "x": 500, "y": 415, "text": "⭐ 4.7 • 15,432 students", "fontSize": 9, "fontFamily": 1, "strokeColor": "#666", "backgroundColor": "transparent"},
            
            # Footer
            {"id": "footer", "type": "rectangle", "x": 30, "y": 450, "width": 740, "height": 35, "strokeColor": "#1565c0", "backgroundColor": "#1565c0"},
            {"id": "footer-text", "type": "text", "x": 50, "y": 465, "text": f"© 2024 {title or 'EduLearn'} | Terms | Privacy | Help Center", "fontSize": 10, "fontFamily": 1, "strokeColor": "#ffffff", "backgroundColor": "transparent"}
        ],
        "appState": {"viewBackgroundColor": "#fafafa"}
    })

def create_business_layout(title, description):
    """Business wireframe with hero and services"""
    return json.dumps({
        "type": "excalidraw", "version": 2,
        "elements": [
            # Header
            {"id": "header", "type": "rectangle", "x": 30, "y": 30, "width": 740, "height": 80, "strokeColor": "#2e7d32", "backgroundColor": "#2e7d32"},
            {"id": "logo", "type": "text", "x": 50, "y": 65, "text": f"{title or 'Business'}", "fontSize": 24, "fontFamily": 1, "strokeColor": "#fff", "backgroundColor": "transparent"},
            {"id": "nav", "type": "text", "x": 500, "y": 65, "text": "Home  About  Services  Contact", "fontSize": 16, "fontFamily": 1, "strokeColor": "#fff", "backgroundColor": "transparent"},
            
            # Hero Section
            {"id": "hero", "type": "rectangle", "x": 30, "y": 130, "width": 740, "height": 150, "strokeColor": "#ddd", "backgroundColor": "#f5f5f5"},
            {"id": "hero-text", "type": "text", "x": 50, "y": 190, "text": f"Welcome to {title or 'Our Business'}\nYour trusted partner for success", "fontSize": 20, "fontFamily": 1, "strokeColor": "#333", "backgroundColor": "transparent"},
            
            # Services Section
            {"id": "services", "type": "rectangle", "x": 30, "y": 300, "width": 740, "height": 250, "strokeColor": "#ddd", "backgroundColor": "#fff"},
            {"id": "services-title", "type": "text", "x": 50, "y": 330, "text": "🏢 Our Services", "fontSize": 18, "fontFamily": 1, "strokeColor": "#333", "backgroundColor": "transparent"},
            {"id": "services-grid", "type": "text", "x": 50, "y": 360, "text": "[Service 1] [Service 2] [Service 3]\nProfessional solutions for your business needs", "fontSize": 16, "fontFamily": 1, "strokeColor": "#333", "backgroundColor": "transparent"}
        ],
        "appState": {"viewBackgroundColor": "#ffffff"}
    })
