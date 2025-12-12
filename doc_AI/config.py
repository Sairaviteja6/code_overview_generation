"""
Configuration settings for the AI Codebase Documentation Generator
"""

# ============================================
# API CONFIGURATION
# ============================================
GEMINI_API_KEY = "AIzaSyCZATSa8a9fjqJUoJwZ5vBk4DDGspBysHo"  # Your API key
GITHUB_TOKEN = "YOUR_GITHUB_TOKEN_HERE"  # Optional: For private repos

# ============================================
# CODE FILE EXTENSIONS
# ============================================
CODE_EXTENSIONS = {
    '.py': '🐍 Python', 
    '.js': '📜 JavaScript', 
    '.jsx': '⚛️ React JSX',
    '.ts': '💙 TypeScript', 
    '.tsx': '⚛️ React TSX', 
    '.java': '☕ Java',
    '.cpp': '⚙️ C++', 
    '.c': '⚙️ C', 
    '.h': '📋 Header', 
    '.cs': '🎯 C#',
    '.php': '🐘 PHP', 
    '.rb': '💎 Ruby', 
    '.go': '🔷 Go', 
    '.rs': '🦀 Rust',
    '.swift': '🍎 Swift', 
    '.kt': '🟣 Kotlin', 
    '.scala': '🔴 Scala',
    '.html': '🌐 HTML', 
    '.css': '🎨 CSS', 
    '.scss': '🎨 SCSS',
    '.sql': '🗄️ SQL', 
    '.sh': '🖥️ Shell', 
    '.yaml': '📝 YAML',
    '.yml': '📝 YAML', 
    '.json': '📋 JSON', 
    '.xml': '📋 XML',
    '.md': '📝 Markdown', 
    '.vue': '💚 Vue', 
    '.dart': '🎯 Dart'
}

# ============================================
# DIRECTORIES TO IGNORE
# ============================================
IGNORE_DIRS = {
    'node_modules', '.git', '__pycache__', 'venv', 'env',
    '.venv', 'build', 'dist', '.idea', '.vscode', 
    'target', 'bin', 'obj', '.next', 'out', 'coverage'
}

# ============================================
# ANALYSIS SETTINGS
# ============================================
MAX_FILE_SIZE_MB = 1  # Maximum file size to analyze
MAX_DIRECTORY_DEPTH = 10  # Maximum depth for directory scanning
MAX_CONTENT_CHARS = 20000  # Maximum characters to send to AI
GEMINI_MODEL = "gemini-2.5-flash"  # Gemini model to use

# ============================================
# ML SETTINGS
# ============================================
ENABLE_ML_ANALYSIS = True  # Enable/disable ML code quality analysis
ML_QUALITY_THRESHOLDS = {
    'excellent': 85,
    'good': 70,
    'fair': 50,
    'poor': 30
}

# ============================================
# UI THEME
# ============================================
THEME = {
    'primary_color': '#667eea',
    'secondary_color': '#764ba2',
    'accent_color': '#f093fb',
    'background': '#0e1117',
    'card_background': '#1a1d29',
    'text_color': '#ffffff',
    'success_color': '#00c851',
    'warning_color': '#ffbb33',
    'error_color': '#ff4444',
    'info_color': '#33b5e5'
}