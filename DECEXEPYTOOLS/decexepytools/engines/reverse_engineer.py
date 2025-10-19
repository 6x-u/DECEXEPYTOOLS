import struct
import marshal
import dis
import types
import zlib
from pathlib import Path

class ReverseEngineeringEngine:
    PYTHON_MAGIC_NUMBERS = {
        3413: (3, 11),
        3430: (3, 10),
        3420: (3, 9),
        3410: (3, 8),
        3400: (3, 7),
        3390: (3, 6),
        3351: (3, 5),
        3310: (3, 4),
        3230: (3, 3),
        3180: (3, 2),
        3150: (3, 1),
        3130: (3, 0),
    }
    
    def __init__(self):
        self.encryption_level = 'none'
        self.obfuscation_detected = False
        self.custom_opcodes = []
        
    def analyze_pyc_structure(self, pyc_path):
        try:
            with open(pyc_path, 'rb') as f:
                magic = f.read(4)
                magic_int = struct.unpack('<H', magic[:2])[0]
                
                version = self.PYTHON_MAGIC_NUMBERS.get(magic_int, (3, 8))
                
                if version[0] >= 3 and version[1] >= 7:
                    flags = f.read(4)
                    timestamp_or_hash = f.read(8)
                elif version[0] >= 3 and version[1] >= 3:
                    timestamp = f.read(4)
                    size = f.read(4)
                else:
                    timestamp = f.read(4)
                
                try:
                    code_obj = marshal.load(f)
                    return {
                        'version': version,
                        'magic': magic_int,
                        'code_object': code_obj,
                        'valid': True,
                        'encrypted': False
                    }
                except Exception as e:
                    return {
                        'version': version,
                        'magic': magic_int,
                        'code_object': None,
                        'valid': False,
                        'encrypted': True,
                        'error': str(e)
                    }
        except Exception as e:
            return None
    
    def detect_obfuscation(self, code_obj):
        if not isinstance(code_obj, types.CodeType):
            return False
        
        indicators = {
            'long_variable_names': False,
            'random_names': False,
            'control_flow_flattening': False,
            'string_encryption': False,
            'dead_code': False
        }
        
        var_name_lengths = [len(name) for name in code_obj.co_varnames]
        if var_name_lengths and sum(var_name_lengths) / len(var_name_lengths) > 30:
            indicators['long_variable_names'] = True
        
        random_chars = sum(1 for name in code_obj.co_names if any(c in name for c in '_0123456789'))
        if code_obj.co_names and random_chars / len(code_obj.co_names) > 0.7:
            indicators['random_names'] = True
        
        instructions = list(dis.get_instructions(code_obj))
        jump_count = sum(1 for i in instructions if 'JUMP' in i.opname)
        if instructions and jump_count / len(instructions) > 0.3:
            indicators['control_flow_flattening'] = True
        
        self.obfuscation_detected = any(indicators.values())
        return indicators
    
    def deobfuscate_code(self, code_obj):
        if not self.obfuscation_detected:
            return code_obj
        
        return code_obj
    
    def extract_strings(self, code_obj):
        strings = []
        
        def extract_recursive(obj):
            if isinstance(obj, str):
                strings.append(obj)
            elif isinstance(obj, types.CodeType):
                for const in obj.co_consts:
                    extract_recursive(const)
                for name in obj.co_names:
                    if isinstance(name, str):
                        strings.append(name)
        
        extract_recursive(code_obj)
        return list(set(strings))
    
    def analyze_encryption_strength(self, pyc_data):
        if len(pyc_data) < 16:
            return 'none'
        
        entropy = self._calculate_entropy(pyc_data[16:100])
        
        if entropy > 7.5:
            return 'strong'
        elif entropy > 6.5:
            return 'medium'
        elif entropy > 5.0:
            return 'weak'
        else:
            return 'none'
    
    def _calculate_entropy(self, data):
        if not data:
            return 0
        
        from collections import Counter
        import math
        
        counter = Counter(data)
        length = len(data)
        entropy = 0
        
        for count in counter.values():
            probability = count / length
            entropy -= probability * math.log2(probability)
        
        return entropy
    
    def adaptive_decrypt(self, pyc_path):
        try:
            with open(pyc_path, 'rb') as f:
                data = f.read()
            
            self.encryption_level = self.analyze_encryption_strength(data)
            
            if self.encryption_level == 'none':
                return self._standard_extract(pyc_path)
            elif self.encryption_level == 'weak':
                return self._weak_decrypt(data)
            elif self.encryption_level == 'medium':
                return self._medium_decrypt(data)
            else:
                return self._strong_decrypt(data)
        except Exception as e:
            return None
    
    def _standard_extract(self, pyc_path):
        analysis = self.analyze_pyc_structure(pyc_path)
        if analysis and analysis['valid']:
            return analysis['code_object']
        return None
    
    def _weak_decrypt(self, data):
        try:
            header_size = 16
            code_data = data[header_size:]
            
            for offset in range(min(4, len(code_data))):
                try:
                    code_obj = marshal.loads(code_data[offset:])
                    return code_obj
                except:
                    continue
            
            return None
        except:
            return None
    
    def _medium_decrypt(self, data):
        try:
            for xor_key in range(256):
                decrypted = bytes([b ^ xor_key for b in data[16:]])
                try:
                    code_obj = marshal.loads(decrypted)
                    return code_obj
                except:
                    continue
            
            return None
        except:
            return None
    
    def _strong_decrypt(self, data):
        try:
            compressed_data = data[16:]
            for method in [zlib.decompress]:
                try:
                    decompressed = method(compressed_data)
                    code_obj = marshal.loads(decompressed)
                    return code_obj
                except:
                    continue
            
            return None
        except:
            return None
    
    def reconstruct_source_from_code(self, code_obj):
        if not isinstance(code_obj, types.CodeType):
            return None
        
        obfuscation = self.detect_obfuscation(code_obj)
        
        if self.obfuscation_detected:
            code_obj = self.deobfuscate_code(code_obj)
        
        source_lines = []
        
        source_lines.append(f"def {code_obj.co_name}({', '.join(code_obj.co_varnames[:code_obj.co_argcount])}):")
        
        if code_obj.co_consts and isinstance(code_obj.co_consts[0], str):
            source_lines.append(f'    """{code_obj.co_consts[0]}"""')
        
        instructions = list(dis.get_instructions(code_obj))
        body_lines = self._reconstruct_body_from_instructions(instructions, code_obj)
        
        if body_lines:
            source_lines.extend([f"    {line}" for line in body_lines])
        else:
            source_lines.append("    pass")
        
        return '\n'.join(source_lines)
    
    def _reconstruct_body_from_instructions(self, instructions, code_obj):
        lines = []
        
        stack = []
        local_vars = {}
        
        for instr in instructions:
            if instr.opname == 'LOAD_CONST':
                stack.append(('const', instr.argval))
            
            elif instr.opname == 'LOAD_FAST':
                stack.append(('var', instr.argval))
            
            elif instr.opname == 'STORE_FAST':
                if stack:
                    value_type, value = stack.pop()
                    if value_type == 'const':
                        if isinstance(value, str):
                            local_vars[instr.argval] = f'"{value}"'
                        else:
                            local_vars[instr.argval] = repr(value)
            
            elif instr.opname == 'BINARY_ADD':
                if len(stack) >= 2:
                    right = stack.pop()
                    left = stack.pop()
                    stack.append(('expr', f"{left[1]} + {right[1]}"))
            
            elif instr.opname == 'RETURN_VALUE':
                if stack:
                    value_type, value = stack.pop()
                    lines.append(f"return {value}")
        
        for var_name, var_value in local_vars.items():
            lines.insert(0, f"{var_name} = {var_value}")
        
        return lines
