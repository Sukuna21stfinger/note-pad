"""
Syntax highlighter for code blocks
"""

import re
from PyQt5.QtGui import QSyntaxHighlighter, QTextDocument, QTextCharFormat, QColor, QFont


class CodeHighlighter(QSyntaxHighlighter):
    """Syntax highlighter for code blocks"""
    
    def __init__(self, document=None):
        super().__init__(document)
        self.setup_formats()
    
    def setup_formats(self):
        """Setup text formatting for different code elements"""
        # Keywords
        self.keyword_format = QTextCharFormat()
        self.keyword_format.setForeground(QColor("#ff79c6"))
        self.keyword_format.setFontWeight(700)
        
        # Strings
        self.string_format = QTextCharFormat()
        self.string_format.setForeground(QColor("#f1fa8c"))
        
        # Comments
        self.comment_format = QTextCharFormat()
        self.comment_format.setForeground(QColor("#6272a4"))
        self.comment_format.setFontItalic(True)
        
        # Numbers
        self.number_format = QTextCharFormat()
        self.number_format.setForeground(QColor("#bd93f9"))
        
        # Functions
        self.function_format = QTextCharFormat()
        self.function_format.setForeground(QColor("#8be9fd"))
        
        # Classes
        self.class_format = QTextCharFormat()
        self.class_format.setForeground(QColor("#50fa7b"))
    
    def highlightBlock(self, text):
        """Highlight a block of code"""
        
        # Python keywords
        python_keywords = [
            'def', 'class', 'if', 'elif', 'else', 'for', 'while', 'try', 'except',
            'finally', 'with', 'import', 'from', 'return', 'yield', 'pass', 'break',
            'continue', 'raise', 'assert', 'lambda', 'and', 'or', 'not', 'in', 'is',
            'True', 'False', 'None', 'self', 'async', 'await'
        ]
        
        # JavaScript keywords
        js_keywords = [
            'function', 'class', 'const', 'let', 'var', 'if', 'else', 'for', 'while',
            'return', 'new', 'this', 'async', 'await', 'try', 'catch', 'finally',
            'import', 'export', 'true', 'false', 'null', 'undefined'
        ]
        
        # Combine keywords
        keywords = python_keywords + js_keywords
        
        # Highlight keywords
        for keyword in keywords:
            pattern = r'\b' + keyword + r'\b'
            for match in re.finditer(pattern, text):
                start = match.start()
                length = len(keyword)
                self.setFormat(start, length, self.keyword_format)
        
        # Highlight strings (both single and double quotes)
        for match in re.finditer(r'".*?"', text):
            start = match.start()
            length = len(match.group())
            self.setFormat(start, length, self.string_format)
        
        for match in re.finditer(r"'.*?'", text):
            start = match.start()
            length = len(match.group())
            self.setFormat(start, length, self.string_format)
        
        # Highlight comments
        comment_index = text.find('#')
        if comment_index >= 0:
            self.setFormat(comment_index, len(text) - comment_index, self.comment_format)
        
        comment_index = text.find('//')
        if comment_index >= 0:
            self.setFormat(comment_index, len(text) - comment_index, self.comment_format)
        
        # Highlight numbers
        for match in re.finditer(r'\b\d+\b', text):
            start = match.start()
            length = len(match.group())
            self.setFormat(start, length, self.number_format)
        
        # Highlight function definitions
        for match in re.finditer(r'\b(def|function)\s+(\w+)', text):
            start = match.start(2)
            length = len(match.group(2))
            self.setFormat(start, length, self.function_format)
        
        # Highlight class definitions
        for match in re.finditer(r'\b(class)\s+(\w+)', text):
            start = match.start(2)
            length = len(match.group(2))
            self.setFormat(start, length, self.class_format)
