import os
from pathlib import Path

class SourceCodeMerger:
    DEVELOPER_HEADER = '''"""
╔══════════════════════════════════════════════════════════════════╗
║                    DECEXEPYTOOLS v2.0                           ║
║            Advanced PyInstaller Decompilation Tool              ║
╚══════════════════════════════════════════════════════════════════╝

Developer: mero
Telegram: @QP4RM
Tool: DECEXEPYTOOLS - Python Executable Decompiler

This file was decompiled using DECEXEPYTOOLS
Copyright (c) 2025 mero. All rights reserved.
"""

'''
    
    def __init__(self):
        self.merged_code = []
        self.imports = set()
        self.functions = []
        self.classes = []
        self.main_code = []
    
    def add_source(self, source_code):
        if not source_code:
            return
        
        if 'DECEXEPYTOOLS' in source_code:
            source_code = source_code.split('"""', 3)[-1] if source_code.count('"""') >= 3 else source_code
        
        lines = source_code.split('\n')
        i = 0
        
        while i < len(lines):
            line = lines[i]
            stripped = line.strip()
            
            if stripped.startswith('import ') or stripped.startswith('from '):
                self.imports.add(stripped)
            elif stripped.startswith('class '):
                class_code = self._extract_block(lines, i)
                if class_code:
                    self.classes.append(class_code)
                    i += len(class_code.split('\n')) - 1
            elif stripped.startswith('def '):
                func_code = self._extract_block(lines, i)
                if func_code:
                    self.functions.append(func_code)
                    i += len(func_code.split('\n')) - 1
            elif stripped and not stripped.startswith('#') and not stripped.startswith('"""'):
                if '__name__' not in stripped and '__main__' not in stripped:
                    if not any(kw in stripped for kw in ['import ', 'from ', 'def ', 'class ']):
                        self.main_code.append(line)
            
            i += 1
    
    def _extract_block(self, lines, start_idx):
        if start_idx >= len(lines):
            return None
        
        block_lines = []
        base_indent = len(lines[start_idx]) - len(lines[start_idx].lstrip())
        block_lines.append(lines[start_idx])
        
        for i in range(start_idx + 1, len(lines)):
            line = lines[i]
            if not line.strip():
                block_lines.append(line)
                continue
            
            current_indent = len(line) - len(line.lstrip())
            if current_indent <= base_indent:
                break
            
            block_lines.append(line)
        
        return '\n'.join(block_lines) if len(block_lines) > 1 else None
    
    
    def generate_merged_source(self):
        result = []
        result.append(self.DEVELOPER_HEADER)
        
        if self.imports:
            result.extend(sorted(self.imports))
            result.append('')
        
        if self.classes:
            result.extend(self.classes)
            result.append('')
        
        if self.functions:
            result.extend(self.functions)
            result.append('')
        
        if self.main_code:
            result.append('if __name__ == "__main__":')
            for line in self.main_code:
                if line.strip():
                    result.append('    ' + line if not line.startswith('    ') else line)
        
        return '\n'.join(result)
