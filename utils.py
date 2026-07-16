

#!/usr/bin/env python3
"""
Utility functions for AI Code Helper
Helper functions for internet checking, highlighting, theming, etc.
"""

import requests
import re
import tkinter as tk
from typing import List, Tuple
import socket
import urllib.parse

def check_internet_connection(timeout: int = 5) -> bool:
    """
    Check if internet connection is available
    
    Args:
        timeout: Timeout in seconds
        
    Returns:
        True if internet is available, False otherwise
    """
    try:
        # Try to connect to a reliable server
        response = requests.get('https://www.google.com', timeout=timeout)
        return response.status_code == 200
    except (requests.exceptions.RequestException, socket.timeout, socket.gaierror):
        try:
            # Fallback: try to resolve DNS
            socket.create_connection(("8.8.8.8", 53), timeout=timeout)
            return True
        except (socket.timeout, socket.gaierror):
            return False

def highlight_keywords(text: str, query: str) -> str:
    """
    Highlight keywords from query in the text
    
    Args:
        text: The text to highlight
        query: The search query containing keywords
        
    Returns:
        Text with highlighted keywords (using simple formatting)
    """
    if not query or not text:
        return text
        
    # Extract meaningful keywords (ignore common words)
    stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them'}
    
    # Extract keywords from query
    keywords = []
    for word in re.findall(r'\b\w+\b', query.lower()):
        if len(word) > 2 and word not in stop_words:
            keywords.append(word)
    
    if not keywords:
        return text
    
    # Highlight keywords in text
    highlighted_text = text
    for keyword in keywords:
        # Use case-insensitive replacement
        pattern = re.compile(re.escape(keyword), re.IGNORECASE)
        highlighted_text = pattern.sub(f"**{keyword}**", highlighted_text)
    
    return highlighted_text

def apply_theme(root: tk.Tk, is_dark: bool = True):
    """
    Apply dark or light theme to the application
    
    Args:
        root: The main Tkinter root window
        is_dark: True for dark theme, False for light theme
    """
    if is_dark:
        # Dark theme colors
        bg_color = '#2b2b2b'
        fg_color = '#ffffff'
        entry_bg = '#404040'
        button_bg = '#404040'
        button_hover = '#505050'
        text_bg = '#1e1e1e'
    else:
        # Light theme colors
        bg_color = '#ffffff'
        fg_color = '#000000'
        entry_bg = '#f0f0f0'
        button_bg = '#e0e0e0'
        button_hover = '#d0d0d0'
        text_bg = '#ffffff'
    
    # Apply theme to all widgets recursively
    apply_theme_recursive(root, is_dark, bg_color, fg_color, entry_bg, button_bg, text_bg)

def apply_theme_recursive(widget, is_dark: bool, bg_color: str, fg_color: str, 
                         entry_bg: str, button_bg: str, text_bg: str):
    """
    Recursively apply theme to all widgets
    
    Args:
        widget: The widget to apply theme to
        is_dark: Whether it's dark theme
        bg_color: Background color
        fg_color: Foreground color
        entry_bg: Entry background color
        button_bg: Button background color
        text_bg: Text widget background color
    """
    try:
        widget_type = widget.winfo_class()
        
        if widget_type in ['Tk', 'Toplevel', 'Frame']:
            widget.configure(bg=bg_color)
        elif widget_type == 'Label':
            widget.configure(bg=bg_color, fg=fg_color)
        elif widget_type == 'Entry':
            widget.configure(bg=entry_bg, fg=fg_color, insertbackground=fg_color)
        elif widget_type == 'Button':
            widget.configure(bg=button_bg, fg=fg_color, relief=tk.FLAT)
        elif widget_type == 'Text':
            widget.configure(bg=text_bg, fg=fg_color, insertbackground=fg_color)
        elif widget_type == 'ScrolledText':
            widget.configure(bg=text_bg, fg=fg_color, insertbackground=fg_color)
            
        # Apply to children
        for child in widget.winfo_children():
            apply_theme_recursive(child, is_dark, bg_color, fg_color, entry_bg, button_bg, text_bg)
            
    except tk.TclError:
        # Some widgets might not support certain options
        pass

def format_code_block(text: str) -> str:
    """
    Format text as a code block with proper indentation
    
    Args:
        text: The text to format
        
    Returns:
        Formatted text with code block markers
    """
    if not text:
        return text
        
    # Check if text contains code-like patterns
    code_indicators = ['def ', 'class ', 'import ', 'from ', 'if __name__', 'function', 'var ', 'let ', 'const ', 'SELECT ', 'INSERT ', 'UPDATE ', 'DELETE ', 'CREATE ', 'ALTER ']
    
    has_code = any(indicator in text for indicator in code_indicators)
    
    if has_code:
        # Add code block markers
        lines = text.split('\n')
        formatted_lines = []
        
        for line in lines:
            # Check if line looks like code
            stripped = line.strip()
            if (stripped.startswith(('def ', 'class ', 'import ', 'from ', 'if ', 'for ', 'while ', 'try:', 'except:', 'with ', 'SELECT ', 'INSERT ', 'UPDATE ', 'DELETE ', 'CREATE ', 'ALTER ')) or
                stripped.endswith(':') or
                stripped.startswith(('var ', 'let ', 'const ', 'function '))):
                formatted_lines.append(f"  {line}")
            else:
                formatted_lines.append(line)
        
        return '\n'.join(formatted_lines)
    
    return text

def extract_code_snippets(text: str) -> List[str]:
    """
    Extract code snippets from text
    
    Args:
        text: The text to extract code from
        
    Returns:
        List of code snippets
    """
    code_snippets = []
    
    # Look for code blocks marked with ```
    code_block_pattern = r'```(?:(\w+)\n)?(.*?)```'
    matches = re.findall(code_block_pattern, text, re.DOTALL)
    
    for language, code in matches:
        if code.strip():
            code_snippets.append({
                'language': language or 'text',
                'code': code.strip()
            })
    
    # Look for inline code marked with `
    inline_code_pattern = r'`([^`]+)`'
    inline_matches = re.findall(inline_code_pattern, text)
    
    for code in inline_matches:
        if code.strip():
            code_snippets.append({
                'language': 'inline',
                'code': code.strip()
            })
    
    return code_snippets

def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename for safe file operations
    
    Args:
        filename: The filename to sanitize
        
    Returns:
        Sanitized filename
    """
    # Remove or replace invalid characters
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    
    # Remove leading/trailing spaces and dots
    filename = filename.strip(' .')
    
    # Ensure filename is not empty
    if not filename:
        filename = 'untitled'
    
    # Limit length
    if len(filename) > 100:
        filename = filename[:100]
    
    return filename

def get_file_extension(language: str) -> str:
    """
    Get file extension for a programming language
    
    Args:
        language: The programming language
        
    Returns:
        File extension with dot
    """
    extensions = {
        'python': '.py',
        'javascript': '.js',
        'typescript': '.ts',
        'java': '.java',
        'cpp': '.cpp',
        'c': '.c',
        'csharp': '.cs',
        'php': '.php',
        'ruby': '.rb',
        'go': '.go',
        'rust': '.rs',
        'swift': '.swift',
        'kotlin': '.kt',
        'scala': '.scala',
        'html': '.html',
        'css': '.css',
        'sql': '.sql',
        'json': '.json',
        'xml': '.xml',
        'yaml': '.yml',
        'markdown': '.md',
        'bash': '.sh',
        'powershell': '.ps1',
        'batch': '.bat'
    }
    
    return extensions.get(language.lower(), '.txt')

def validate_api_key(api_key: str) -> bool:
    """
    Validate API key format (basic validation)
    
    Args:
        api_key: The API key to validate
        
    Returns:
        True if valid format, False otherwise
    """
    if not api_key or not isinstance(api_key, str):
        return False
    
    # Basic validation - should be non-empty and reasonable length
    if len(api_key.strip()) < 10:
        return False
    
    # Check for common invalid patterns
    invalid_patterns = ['your_api_key', 'api_key_here', 'replace_me', 'test_key']
    if any(pattern in api_key.lower() for pattern in invalid_patterns):
        return False
    
    return True

def format_timestamp(timestamp: str) -> str:
    """
    Format timestamp for display
    
    Args:
        timestamp: ISO format timestamp
        
    Returns:
        Formatted timestamp string
    """
    try:
        from datetime import datetime
        dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    except:
        return timestamp

def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncate text to specified length
    
    Args:
        text: The text to truncate
        max_length: Maximum length
        suffix: Suffix to add when truncating
        
    Returns:
        Truncated text
    """
    if not text or len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix

def clean_html_tags(text: str) -> str:
    """
    Remove HTML tags from text
    
    Args:
        text: Text that may contain HTML tags
        
    Returns:
        Cleaned text without HTML tags
    """
    if not text:
        return text
    
    # Simple HTML tag removal
    clean = re.compile('<.*?>')
    return re.sub(clean, '', text)

def is_code_language(text: str) -> bool:
    """
    Check if text appears to be code
    
    Args:
        text: The text to check
        
    Returns:
        True if text appears to be code
    """
    if not text:
        return False
    
    # Code indicators
    code_patterns = [
        r'\b(def|class|import|from|if|for|while|try|except|with)\s+',  # Python
        r'\b(function|var|let|const|if|for|while|try|catch)\s+',      # JavaScript
        r'\b(public|private|class|interface|extends|implements)\s+',  # Java/C#
        r'\b(SELECT|INSERT|UPDATE|DELETE|CREATE|ALTER)\s+',          # SQL
        r'#include\s*<',                                             # C/C++
        r'<\?php',                                                   # PHP
        r'#!/',                                                      # Shell scripts
    ]
    
    for pattern in code_patterns:
        if re.search(pattern, text, re.IGNORECASE):
            return True
    
    return False

def get_similarity_score(text1: str, text2: str) -> float:
    """
    Calculate simple similarity score between two texts
    
    Args:
        text1: First text
        text2: Second text
        
    Returns:
        Similarity score between 0 and 1
    """
    if not text1 or not text2:
        return 0.0
    
    # Convert to lowercase and split into words
    words1 = set(text1.lower().split())
    words2 = set(text2.lower().split())
    
    if not words1 or not words2:
        return 0.0
    
    # Calculate Jaccard similarity
    intersection = words1.intersection(words2)
    union = words1.union(words2)
    
    return len(intersection) / len(union) if union else 0.0
