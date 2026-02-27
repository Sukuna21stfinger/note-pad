"""
Table support for notes
"""

import re


class TableGenerator:
    """Generate HTML tables from text"""
    
    @staticmethod
    def create_table(rows=2, cols=3):
        """
        Create a basic table HTML
        
        Args:
            rows: Number of rows
            cols: Number of columns
            
        Returns:
            HTML table string
        """
        html = '<table style="border-collapse: collapse; width: 100%; margin: 12px 0;">'
        html += '<tbody>'
        
        for r in range(rows):
            html += '<tr>'
            for c in range(cols):
                style = 'padding: 8px; border: 1px solid #d9cbbe; background-color: #fefbf3;'
                html += f'<td style="{style}"></td>'
            html += '</tr>'
        
        html += '</tbody>'
        html += '</table>'
        
        return html
    
    @staticmethod
    def detect_table_markdown(text):
        """
        Detect if text contains markdown table syntax
        
        Args:
            text: Text to check
            
        Returns:
            Boolean indicating if table markdown is detected
        """
        table_pattern = r'^\|.*\|$'
        return bool(re.search(table_pattern, text, re.MULTILINE))
    
    @staticmethod
    def markdown_table_to_html(text):
        """
        Convert markdown table to HTML
        
        Markdown format:
        | Header 1 | Header 2 |
        |----------|----------|
        | Cell 1   | Cell 2   |
        
        Args:
            text: Text containing markdown table
            
        Returns:
            Text with HTML table
        """
        lines = text.split('\n')
        result = []
        i = 0
        
        while i < len(lines):
            line = lines[i].strip()
            
            # Check if this is a table header
            if line.startswith('|') and line.endswith('|'):
                # Try to get separator and body
                if i + 1 < len(lines):
                    separator = lines[i + 1].strip()
                    if separator.startswith('|') and all(c in '|-: ' for c in separator):
                        # This is a table!
                        html = TableGenerator._parse_markdown_table(lines, i)
                        result.append(html)
                        # Skip processed lines
                        i += 2
                        while i < len(lines) and lines[i].strip().startswith('|') and lines[i].strip().endswith('|'):
                            i += 1
                        continue
            
            result.append(line)
            i += 1
        
        return '\n'.join(result)
    
    @staticmethod
    def _parse_markdown_table(lines, start_idx):
        """
        Parse markdown table from lines
        
        Args:
            lines: List of text lines
            start_idx: Starting index of table
            
        Returns:
            HTML table string
        """
        html = '<table style="border-collapse: collapse; width: 100%; margin: 12px 0; background-color: #fefbf3;">'
        
        # Header row
        header_line = lines[start_idx].strip('|').strip()
        headers = [h.strip() for h in header_line.split('|')]
        
        html += '<thead>'
        html += '<tr style="background-color: #d4a574;">'
        for header in headers:
            html += f'<th style="padding: 10px; border: 1px solid #c9bba8; color: white; font-weight: bold; text-align: left;">{header}</th>'
        html += '</tr>'
        html += '</thead>'
        
        # Body rows
        html += '<tbody>'
        i = start_idx + 2  # Skip header and separator
        while i < len(lines):
            line = lines[i].strip()
            if not line.startswith('|') or not line.endswith('|'):
                break
            
            row_data = line.strip('|').strip()
            cells = [c.strip() for c in row_data.split('|')]
            
            html += '<tr>'
            for cell in cells:
                html += f'<td style="padding: 8px; border: 1px solid #d9cbbe;">{cell}</td>'
            html += '</tr>'
            
            i += 1
        
        html += '</tbody>'
        html += '</table>'
        
        return html
