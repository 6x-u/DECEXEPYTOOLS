import os
import sys
import marshal
import dis
import types
import importlib.util
from pathlib import Path
from io import StringIO
try:
    import uncompyle6
    from uncompyle6.main import decompile
except:
    uncompyle6 = None
try:
    import xdis
    from xdis.load import load_module
except:
    xdis = None
    load_module = None

try:
    from .bytecode_analyzer import AdvancedBytecodeAnalyzer
    from .reverse_engineer import ReverseEngineeringEngine
    from .opcode_translator import OpcodeTranslator
    from .pyc_t import PycTranslator
    from .rev_e import ReverseEngineCore
except:
    AdvancedBytecodeAnalyzer = None
    ReverseEngineeringEngine = None
    OpcodeTranslator = None
    PycTranslator = None
    ReverseEngineCore = None

class AdvancedDecompilationEngine:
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
    
    def __init__(self, progress_callback=None):
        self.progress_callback = progress_callback
        self.decompiled_code = {}
        self.failed_files = []
        self.bytecode_analyzer = AdvancedBytecodeAnalyzer() if AdvancedBytecodeAnalyzer else None
        self.reverse_engineer = ReverseEngineeringEngine() if ReverseEngineeringEngine else None
        self.opcode_translator = OpcodeTranslator() if OpcodeTranslator else None
        self.pyc_translator = PycTranslator() if PycTranslator else None
        self.reverse_core = ReverseEngineCore() if ReverseEngineCore else None
        
    def _update_progress(self, message, step=None, total=None):
        if self.progress_callback:
            self.progress_callback(message, step, total)
    
    def decompile_pyc(self, pyc_path):
        if not os.path.exists(pyc_path):
            return None
        
        temp_out_name = None
        try:
            if uncompyle6:
                import subprocess
                import tempfile
                
                try:
                    temp_out = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.py')
                    temp_out_name = temp_out.name
                    temp_out.close()
                    
                    result = subprocess.run(
                        ['uncompyle6', '-o', temp_out_name, pyc_path],
                        capture_output=True,
                        text=True,
                        timeout=30
                    )
                    
                    if result.returncode == 0 and os.path.exists(temp_out_name):
                        file_size = os.path.getsize(temp_out_name)
                        if file_size > 50:
                            with open(temp_out_name, 'r', encoding='utf-8', errors='ignore') as f:
                                code = f.read()
                            os.remove(temp_out_name)
                            if code.strip() and len(code.strip()) > 20:
                                return self._post_process_code(code)
                    
                    if temp_out_name and os.path.exists(temp_out_name):
                        os.remove(temp_out_name)
                    
                    return self._fallback_decompile(pyc_path)
                    
                except subprocess.TimeoutExpired:
                    if temp_out_name and os.path.exists(temp_out_name):
                        os.remove(temp_out_name)
                    return self._fallback_decompile(pyc_path)
                except Exception as e:
                    if temp_out_name and os.path.exists(temp_out_name):
                        os.remove(temp_out_name)
                    return self._fallback_decompile(pyc_path)
            else:
                return self._advanced_bytecode_analysis(pyc_path)
        except Exception as e:
            if temp_out_name and os.path.exists(temp_out_name):
                os.remove(temp_out_name)
            return self._advanced_bytecode_analysis(pyc_path)
    
    def _detect_python_version(self, file_obj):
        magic = file_obj.read(4)
        file_obj.seek(0)
        
        version_map = {
            b'\x55\x0d\x0d\x0a': (3, 5),
            b'\x33\x0d\x0d\x0a': (3, 6),
            b'\x42\x0d\x0d\x0a': (3, 7),
            b'\x55\x0d\x0d\x0a': (3, 8),
            b'\x61\x0d\x0d\x0a': (3, 9),
            b'\x6f\x0d\x0d\x0a': (3, 10),
            b'\xa7\x0d\x0d\x0a': (3, 11),
        }
        
        return version_map.get(magic, (3, 8))
    
    def _fallback_decompile(self, pyc_path):
        if self.reverse_core:
            self._update_progress(f"Deep analyzing {os.path.basename(pyc_path)}...")
            try:
                analysis = self.reverse_core.deep_analyze(pyc_path)
                if analysis and analysis.get('success_probability', 0) > 60:
                    code_obj = self.reverse_core.multi_layer_decrypt(pyc_path)
                    if code_obj and isinstance(code_obj, types.CodeType):
                        self._update_progress(f"Multi-layer decryption successful!")
                        reconstructed = self._advanced_reconstruct(code_obj)
                        if reconstructed and len(reconstructed) > 100:
                            return reconstructed
            except Exception as e:
                self._update_progress(f"Reverse engineering failed: {str(e)[:50]}")
        
        if self.reverse_engineer:
            self._update_progress(f"Attempting adaptive decryption on {os.path.basename(pyc_path)}...")
            try:
                code_obj = self.reverse_engineer.adaptive_decrypt(pyc_path)
                if code_obj and isinstance(code_obj, types.CodeType):
                    self._update_progress(f"Successfully decrypted {os.path.basename(pyc_path)}")
                    reconstructed = self._advanced_reconstruct(code_obj)
                    if reconstructed and len(reconstructed) > 100:
                        return reconstructed
            except Exception as e:
                self._update_progress(f"Adaptive decryption failed: {str(e)[:50]}")
        
        if self.pyc_translator:
            self._update_progress(f"Translating PYC {os.path.basename(pyc_path)}...")
            try:
                translated = self.pyc_translator.translate_pyc_file(pyc_path)
                if translated and len(translated) > 100:
                    self._update_progress(f"PYC translation successful!")
                    return self.DEVELOPER_HEADER + translated
            except Exception as e:
                self._update_progress(f"PYC translation failed: {str(e)[:50]}")
        
        try:
            if xdis and load_module:
                with open(pyc_path, 'rb') as f:
                    magic = f.read(4)
                    f.read(4)
                    
                    try:
                        f.seek(0)
                        code_obj = load_module(pyc_path)[0]
                        return self._reconstruct_from_code_object(code_obj)
                    except:
                        pass
        except:
            pass
        
        return self._bytecode_to_source(pyc_path)
    
    def _advanced_bytecode_analysis(self, pyc_path):
        try:
            with open(pyc_path, 'rb') as f:
                magic = f.read(4)
                timestamp = f.read(4)
                size_or_hash = f.read(4)
                
                try:
                    code_obj = marshal.load(f)
                except:
                    f.read(4)
                    code_obj = marshal.load(f)
                
                if self.bytecode_analyzer:
                    self._update_progress(f"Analyzing bytecode structure...")
                    try:
                        reconstructed = self.bytecode_analyzer.reconstruct_from_bytecode(code_obj)
                        if reconstructed and len(reconstructed) > 50 and 'pass' not in reconstructed[-20:]:
                            self._update_progress(f"Successfully analyzed bytecode")
                            return self.DEVELOPER_HEADER + reconstructed
                    except Exception as e:
                        self._update_progress(f"Bytecode analysis failed: {str(e)[:50]}")
                
                if self.opcode_translator:
                    self._update_progress(f"Translating opcodes...")
                    try:
                        translated = self.opcode_translator.translate_bytecode_to_python(code_obj)
                        if translated and len(translated) > 50:
                            self._update_progress(f"Successfully translated opcodes")
                            return self.DEVELOPER_HEADER + translated
                    except Exception as e:
                        self._update_progress(f"Opcode translation failed: {str(e)[:50]}")
                
                return self._reconstruct_from_code_object(code_obj)
        except Exception as e:
            return f"{self.DEVELOPER_HEADER}import sys\n\nprint('Decompilation failed: {str(e)}')\n"
    
    def _advanced_reconstruct(self, code_obj):
        if not isinstance(code_obj, types.CodeType):
            return self.DEVELOPER_HEADER + "pass\n"
        
        if self.reverse_engineer:
            reconstructed = self.reverse_engineer.reconstruct_source_from_code(code_obj)
            if reconstructed and len(reconstructed) > 50:
                return self.DEVELOPER_HEADER + reconstructed
        
        if self.bytecode_analyzer:
            reconstructed = self.bytecode_analyzer.reconstruct_from_bytecode(code_obj)
            if reconstructed and len(reconstructed) > 50:
                return self.DEVELOPER_HEADER + reconstructed
        
        return self._reconstruct_from_code_object(code_obj)
    
    def _reconstruct_from_code_object(self, code_obj):
        if not isinstance(code_obj, types.CodeType):
            return self.DEVELOPER_HEADER + "pass\n"
        
        source_lines = []
        source_lines.append(self.DEVELOPER_HEADER)
        source_lines.append("import sys")
        source_lines.append("import os")
        source_lines.append("")
        
        if code_obj.co_names:
            imports = set()
            for name in code_obj.co_names:
                if name in sys.builtin_module_names or name in ['os', 'sys', 'time', 'json', 're']:
                    imports.add(name)
            
            for imp in sorted(imports):
                source_lines.append(f"import {imp}")
        
        source_lines.append("")
        
        for const in code_obj.co_consts:
            if isinstance(const, types.CodeType):
                func_code = self._reconstruct_function(const)
                source_lines.extend(func_code)
                source_lines.append("")
        
        if code_obj.co_code:
            bytecode_analysis = self._analyze_bytecode_patterns(code_obj)
            source_lines.extend(bytecode_analysis)
        
        return "\n".join(source_lines)
    
    def _reconstruct_function(self, code_obj):
        func_lines = []
        func_name = code_obj.co_name
        args = code_obj.co_varnames[:code_obj.co_argcount]
        
        if func_name == '<module>':
            return []
        
        arg_str = ", ".join(args) if args else ""
        func_lines.append(f"def {func_name}({arg_str}):")
        
        if code_obj.co_consts and isinstance(code_obj.co_consts[0], str):
            docstring = code_obj.co_consts[0]
            if '\n' in docstring:
                func_lines.append(f'    """')
                func_lines.append(f'    {docstring}')
                func_lines.append(f'    """')
            else:
                func_lines.append(f'    """{docstring}"""')
        
        body_lines = self._analyze_function_body(code_obj)
        if body_lines:
            func_lines.extend(['    ' + line for line in body_lines])
        else:
            func_lines.append("    pass")
        
        return func_lines
    
    def _analyze_function_body(self, code_obj):
        body = []
        
        instructions = list(dis.get_instructions(code_obj))
        
        var_assignments = {}
        for i, instr in enumerate(instructions):
            if instr.opname == 'LOAD_CONST':
                if i + 1 < len(instructions):
                    next_instr = instructions[i + 1]
                    if next_instr.opname in ['STORE_NAME', 'STORE_FAST', 'STORE_GLOBAL']:
                        var_name = next_instr.argval
                        const_value = instr.argval
                        if isinstance(const_value, str):
                            var_assignments[var_name] = f'"{const_value}"'
                        else:
                            var_assignments[var_name] = repr(const_value)
        
        for var, value in var_assignments.items():
            body.append(f"{var} = {value}")
        
        has_return = any(instr.opname.startswith('RETURN') for instr in instructions)
        if has_return:
            for instr in instructions:
                if instr.opname == 'RETURN_VALUE':
                    if instr.argval is not None:
                        body.append(f"return {repr(instr.argval)}")
                    else:
                        body.append("return None")
                    break
        
        return body if body else ["pass"]
    
    def _analyze_bytecode_patterns(self, code_obj):
        patterns = []
        instructions = list(dis.get_instructions(code_obj))
        
        main_code = []
        for instr in instructions:
            if instr.opname == 'LOAD_CONST' and isinstance(instr.argval, str):
                if '__name__' in code_obj.co_names:
                    main_code.append('if __name__ == "__main__":')
                    main_code.append('    pass')
                    break
        
        return main_code if main_code else ["pass"]
    
    def _bytecode_to_source(self, pyc_path):
        try:
            with open(pyc_path, 'rb') as f:
                magic = f.read(4)
                f.read(12)
                code_obj = marshal.load(f)
                
                source = []
                source.append(self.DEVELOPER_HEADER)
                source.append("import sys")
                source.append("")
                
                if hasattr(code_obj, 'co_names'):
                    for name in code_obj.co_names:
                        if name not in ['__name__', '__main__', '__file__']:
                            source.append(f"{name} = None")
                
                source.append("")
                source.append('if __name__ == "__main__":')
                source.append('    pass')
                
                return "\n".join(source)
        except:
            return self.DEVELOPER_HEADER + "pass\n"
    
    def _post_process_code(self, code):
        lines = code.split('\n')
        cleaned = []
        
        for line in lines:
            if not line.strip().startswith('#'):
                cleaned.append(line)
        
        final_code = self.DEVELOPER_HEADER + '\n'.join(cleaned)
        return final_code
    
    def batch_decompile(self, pyc_files):
        total = len(pyc_files)
        results = {}
        
        for idx, pyc_file in enumerate(pyc_files):
            self._update_progress(f"Decompiling: {os.path.basename(pyc_file)}", idx + 1, total)
            
            try:
                source_code = self.decompile_pyc(pyc_file)
                if source_code:
                    results[pyc_file] = source_code
                else:
                    self.failed_files.append(pyc_file)
            except Exception as e:
                self.failed_files.append(pyc_file)
        
        return results
