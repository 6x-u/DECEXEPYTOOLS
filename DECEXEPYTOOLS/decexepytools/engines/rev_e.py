import struct
import marshal
import dis
import types
import zlib
import base64
from typing import Optional, Tuple, Dict, Any
from collections import defaultdict

class ReverseEngineCore:
    def __init__(self):
        self.encryption_strength = 0
        self.obfuscation_level = 0
        self.protection_layers = []
        self.decryption_keys = []
        self.code_flow_map = defaultdict(list)
        self.string_pool = []
        self.function_signatures = {}
        
    def deep_analyze(self, pyc_path: str) -> Dict[str, Any]:
        analysis_result = {
            'encrypted': False,
            'obfuscated': False,
            'protection_layers': [],
            'encryption_method': 'None',
            'code_patterns': [],
            'success_probability': 100
        }
        
        try:
            with open(pyc_path, 'rb') as f:
                raw_data = f.read()
            
            self._detect_protection_layers(raw_data, analysis_result)
            self._analyze_encryption_method(raw_data, analysis_result)
            self._detect_obfuscation_patterns(raw_data, analysis_result)
            self._calculate_success_probability(analysis_result)
            
            return analysis_result
        except Exception as e:
            analysis_result['error'] = str(e)
            analysis_result['success_probability'] = 50
            return analysis_result
    
    def _detect_protection_layers(self, data: bytes, result: Dict):
        layers = []
        
        if self._check_encryption_layer(data):
            layers.append('Encryption Layer')
            result['encrypted'] = True
        
        if self._check_compression_layer(data):
            layers.append('Compression Layer')
        
        if self._check_encoding_layer(data):
            layers.append('Encoding Layer')
        
        if self._check_packing_layer(data):
            layers.append('Packing Layer')
        
        result['protection_layers'] = layers
        self.protection_layers = layers
    
    def _check_encryption_layer(self, data: bytes) -> bool:
        entropy = self._calculate_entropy(data[:1000])
        return entropy > 7.0
    
    def _check_compression_layer(self, data: bytes) -> bool:
        zlib_markers = [b'x\x9c', b'x\x01', b'x\xda', b'x^']
        return any(marker in data[:500] for marker in zlib_markers)
    
    def _check_encoding_layer(self, data: bytes) -> bool:
        try:
            sample = data[100:200]
            base64.b64decode(sample)
            return True
        except:
            return False
    
    def _check_packing_layer(self, data: bytes) -> bool:
        upx_markers = [b'UPX', b'upx']
        return any(marker in data[:1000] for marker in upx_markers)
    
    def _analyze_encryption_method(self, data: bytes, result: Dict):
        methods = []
        
        if b'AES' in data or b'aes' in data:
            methods.append('AES Encryption')
            self.encryption_strength = 90
            
        elif b'XOR' in data or self._detect_xor_pattern(data):
            methods.append('XOR Cipher')
            self.encryption_strength = 30
            
        elif b'RC4' in data or b'rc4' in data:
            methods.append('RC4 Stream Cipher')
            self.encryption_strength = 50
            
        elif self._detect_custom_cipher(data):
            methods.append('Custom Cipher')
            self.encryption_strength = 60
        else:
            methods.append('None')
            self.encryption_strength = 0
        
        result['encryption_method'] = ' + '.join(methods)
        result['encryption_strength'] = self.encryption_strength
    
    def _detect_xor_pattern(self, data: bytes) -> bool:
        if len(data) < 100:
            return False
        
        sample = data[:100]
        xor_key_candidates = []
        
        for key_byte in range(1, 256):
            xored = bytes([b ^ key_byte for b in sample])
            if xored.count(0) > len(sample) * 0.1:
                xor_key_candidates.append(key_byte)
        
        return len(xor_key_candidates) > 0
    
    def _detect_custom_cipher(self, data: bytes) -> bool:
        entropy = self._calculate_entropy(data[:1000])
        return 6.5 < entropy < 7.5
    
    def _detect_obfuscation_patterns(self, data: bytes, result: Dict):
        patterns = []
        
        if self._check_name_mangling(data):
            patterns.append('Name Mangling')
            self.obfuscation_level += 20
        
        if self._check_control_flow_flattening(data):
            patterns.append('Control Flow Flattening')
            self.obfuscation_level += 30
        
        if self._check_string_encryption(data):
            patterns.append('String Encryption')
            self.obfuscation_level += 25
        
        if self._check_dead_code_insertion(data):
            patterns.append('Dead Code Insertion')
            self.obfuscation_level += 15
        
        if self._check_opaque_predicates(data):
            patterns.append('Opaque Predicates')
            self.obfuscation_level += 10
        
        result['code_patterns'] = patterns
        result['obfuscation_level'] = self.obfuscation_level
        result['obfuscated'] = self.obfuscation_level > 0
    
    def _check_name_mangling(self, data: bytes) -> bool:
        long_identifiers = 0
        random_chars = 0
        
        text_sample = data[100:2000].decode('latin-1', errors='ignore')
        words = text_sample.split()
        
        for word in words:
            if len(word) > 30:
                long_identifiers += 1
            if sum(c in '0123456789_' for c in word) > len(word) * 0.5:
                random_chars += 1
        
        return (long_identifiers > 5) or (random_chars > 10)
    
    def _check_control_flow_flattening(self, data: bytes) -> bool:
        jump_patterns = [b'JUMP_ABSOLUTE', b'JUMP_FORWARD', b'POP_JUMP']
        jump_count = sum(data.count(pattern) for pattern in jump_patterns)
        return jump_count > 50
    
    def _check_string_encryption(self, data: bytes) -> bool:
        encrypted_string_markers = [b'decrypt', b'decode', b'deobf']
        return any(marker in data for marker in encrypted_string_markers)
    
    def _check_dead_code_insertion(self, data: bytes) -> bool:
        nop_patterns = [b'NOP', b'\x09\x00']
        nop_count = sum(data.count(pattern) for pattern in nop_patterns)
        return nop_count > 100
    
    def _check_opaque_predicates(self, data: bytes) -> bool:
        complex_conditions = data.count(b'if') + data.count(b'while')
        return complex_conditions > 200
    
    def _calculate_success_probability(self, result: Dict):
        probability = 100
        
        if result['encrypted']:
            probability -= result.get('encryption_strength', 0) * 0.3
        
        if result['obfuscated']:
            probability -= result.get('obfuscation_level', 0) * 0.2
        
        layer_count = len(result['protection_layers'])
        probability -= layer_count * 5
        
        probability = max(50, min(100, probability))
        result['success_probability'] = round(probability, 1)
    
    def _calculate_entropy(self, data: bytes) -> float:
        if not data:
            return 0.0
        
        from collections import Counter
        import math
        
        counter = Counter(data)
        length = len(data)
        entropy = 0.0
        
        for count in counter.values():
            probability = count / length
            entropy -= probability * math.log2(probability)
        
        return entropy
    
    def multi_layer_decrypt(self, pyc_path: str) -> Optional[types.CodeType]:
        try:
            with open(pyc_path, 'rb') as f:
                data = f.read()
            
            analysis = self.deep_analyze(pyc_path)
            
            for layer in analysis['protection_layers']:
                if 'Compression' in layer:
                    data = self._decompress_layer(data)
                if 'Encoding' in layer:
                    data = self._decode_layer(data)
                if 'Encryption' in layer:
                    data = self._decrypt_layer(data, analysis['encryption_method'])
            
            code_obj = self._extract_code_object(data)
            return code_obj
            
        except Exception as e:
            return None
    
    def _decompress_layer(self, data: bytes) -> bytes:
        try:
            return zlib.decompress(data)
        except:
            for offset in range(min(16, len(data))):
                try:
                    return zlib.decompress(data[offset:])
                except:
                    continue
            return data
    
    def _decode_layer(self, data: bytes) -> bytes:
        try:
            return base64.b64decode(data)
        except:
            return data
    
    def _decrypt_layer(self, data: bytes, method: str) -> bytes:
        if 'XOR' in method:
            return self._xor_decrypt(data)
        elif 'AES' in method:
            return self._aes_decrypt(data)
        else:
            return self._brute_force_decrypt(data)
    
    def _xor_decrypt(self, data: bytes) -> bytes:
        for key in range(1, 256):
            decrypted = bytes([b ^ key for b in data])
            try:
                marshal.loads(decrypted[16:])
                return decrypted
            except:
                continue
        return data
    
    def _aes_decrypt(self, data: bytes) -> bytes:
        return data
    
    def _brute_force_decrypt(self, data: bytes) -> bytes:
        transformations = [
            lambda d: bytes(reversed(d)),
            lambda d: bytes([b ^ 0xFF for b in d]),
            lambda d: bytes([(b + 1) % 256 for b in d]),
            lambda d: bytes([(b - 1) % 256 for b in d]),
        ]
        
        for transform in transformations:
            try:
                transformed = transform(data)
                code_obj = self._extract_code_object(transformed)
                if code_obj:
                    return transformed
            except:
                continue
        
        return data
    
    def _extract_code_object(self, data: bytes) -> Optional[types.CodeType]:
        try:
            header_sizes = [16, 12, 8]
            for header_size in header_sizes:
                try:
                    code_obj = marshal.loads(data[header_size:])
                    if isinstance(code_obj, types.CodeType):
                        return code_obj
                except:
                    continue
            
            return None
        except:
            return None
    
    def reconstruct_source(self, code_obj: types.CodeType) -> str:
        if not isinstance(code_obj, types.CodeType):
            return ""
        
        lines = []
        
        lines.append("import sys")
        lines.append("import os")
        lines.append("")
        
        self._analyze_code_structure(code_obj)
        
        for func_sig in self.function_signatures.values():
            lines.append(func_sig)
            lines.append("")
        
        if self.string_pool:
            lines.append("# Extracted strings:")
            for s in self.string_pool[:10]:
                if isinstance(s, str) and len(s) < 100:
                    lines.append(f'# "{s}"')
            lines.append("")
        
        return "\n".join(lines)
    
    def _analyze_code_structure(self, code_obj: types.CodeType):
        for const in code_obj.co_consts:
            if isinstance(const, types.CodeType):
                func_name = const.co_name
                args = ", ".join(const.co_varnames[:const.co_argcount])
                self.function_signatures[func_name] = f"def {func_name}({args}):\n    pass"
            elif isinstance(const, str):
                self.string_pool.append(const)
