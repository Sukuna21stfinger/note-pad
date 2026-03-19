"""
Markdown processor for converting markdown syntax to HTML
"""

import re
from html import escape


class MarkdownProcessor:
    """Convert markdown syntax to HTML"""
    
    @staticmethod
    def markdown_to_html(text):
        """
        Convert markdown text to HTML
        
        Supported markdown:
        # Headers (h1-h6)
        **bold** or __bold__
        *italic* or _italic_
        ~~strikethrough~~
        `code`
        ```language code block
        [link text](url)
        - list items
        1. numbered items
        > quotes
        
        Args:
            text: Markdown text
            
        Returns:
            HTML formatted text
        """
        if not text:
            return text
        
        # Save code blocks before any processing (raw, unescaped)
        code_blocks = []
        def save_code_block(match):
            code_blocks.append(match.group(0))
            return f"__CODE_BLOCK_{len(code_blocks)-1}__"
        
        text = re.sub(r'```[\s\S]*?```', save_code_block, text)
        
        # Escape HTML special chars in the remaining text only
        html = escape(text)
        
        # Inline code
        html = re.sub(r'`([^`]+)`', r'<code style="background-color: #f0e6d2; padding: 2px 4px; border-radius: 3px; font-family: monospace;">\1</code>', html)
        
        # Headings
        html = re.sub(r'^### (.*?)$', r'<h3 style="font-size: 18px; font-weight: bold; margin: 12px 0 6px 0; color: #a87f4a;">\1</h3>', html, flags=re.MULTILINE)
        html = re.sub(r'^## (.*?)$', r'<h2 style="font-size: 22px; font-weight: bold; margin: 15px 0 8px 0; color: #a87f4a;">\1</h2>', html, flags=re.MULTILINE)
        html = re.sub(r'^# (.*?)$', r'<h1 style="font-size: 28px; font-weight: bold; margin: 18px 0 10px 0; color: #a87f4a;">\1</h1>', html, flags=re.MULTILINE)
        
        # Strikethrough
        html = re.sub(r'~~(.*?)~~', r'<strike>\1</strike>', html)
        
        # Bold (before italic to avoid conflicts)
        html = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', html)
        html = re.sub(r'__(.*?)__', r'<b>\1</b>', html)
        
        # Italic
        html = re.sub(r'\*(.*?)\*', r'<i>\1</i>', html)
        html = re.sub(r'_(.*?)_', r'<i>\1</i>', html)
        
        # Links
        html = re.sub(r'\[(.*?)\]\((.*?)\)', r'<a href="\2" style="color: #d4a574;">\1</a>', html)
        
        # Blockquotes
        html = re.sub(r'^&gt; (.*?)$', r'<div style="border-left: 4px solid #d4a574; padding-left: 12px; margin: 8px 0; color: #5a5a5a; font-style: italic;">\1</div>', html, flags=re.MULTILINE)
        
        # Unordered lists
        html = re.sub(r'^[\*\-] (.*?)$', r'<div style="margin-left: 20px; margin: 4px 0;">• \1</div>', html, flags=re.MULTILINE)
        
        # Ordered lists
        html = re.sub(r'^\d+\. (.*?)$', r'<div style="margin-left: 20px; margin: 4px 0;">\g<0></div>', html, flags=re.MULTILINE)
        
        # Restore code blocks
        for i, code_block in enumerate(code_blocks):
            match = re.match(r'```(\w*)\n([\s\S]*?)\n```', code_block)
            if match:
                language = match.group(1) or 'text'
                code_content = escape(match.group(2))
                styled_block = f'<pre style="background-color: #2c2c2c; color: #e8e8e8; padding: 12px; border-radius: 4px; overflow-x: auto; margin: 8px 0; font-family: monospace; font-size: 12px;"><code>{code_content}</code></pre>'
            else:
                code_content = escape(code_block.strip('`'))
                styled_block = f'<pre style="background-color: #2c2c2c; color: #e8e8e8; padding: 12px; border-radius: 4px; overflow-x: auto; margin: 8px 0; font-family: monospace; font-size: 12px;"><code>{code_content}</code></pre>'
            
            html = html.replace(f'__CODE_BLOCK_{i}__', styled_block)
        
        return html
    
    @staticmethod
    def detect_markdown(text):
        """
        Check if text contains markdown syntax
        
        Args:
            text: Text to check
            
        Returns:
            Boolean indicating if markdown is detected
        """
        markdown_patterns = [
            r'^#+\s',  # Headings
            r'\*\*.*?\*\*',  # Bold
            r'__.*?__',  # Bold
            r'\*.*?\*',  # Italic
            r'_.*?_',  # Italic
            r'~~.*?~~',  # Strikethrough
            r'```',  # Code blocks
            r'`.*?`',  # Inline code
            r'\[.*?\]\(.*?\)',  # Links
            r'^>\s',  # Blockquotes
            r'^[\*\-]\s',  # Unordered lists
            r'^\d+\.\s',  # Ordered lists
        ]
        
        for pattern in markdown_patterns:
            if re.search(pattern, text, re.MULTILINE):
                return True
        
        return False
