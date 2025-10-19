import os
import struct
import hashlib
from pathlib import Path
from datetime import datetime

class ExeAnalyzer:
    def __init__(self):
        self.exe_info = {}
        self.build_method = "Unknown"
        self.python_version = "Unknown"
        self.packer_type = "Unknown"
        self.encryption_level = "None"
        self.obfuscation_detected = False
        
    def analyze_exe(self, exe_path):
        if not os.path.exists(exe_path):
            return None
        
        file_size = os.path.getsize(exe_path)
        file_hash = self._calculate_hash(exe_path)
        
        self.exe_info = {
            'path': exe_path,
            'size': file_size,
            'size_mb': round(file_size / (1024 * 1024), 2),
            'md5': file_hash['md5'],
            'sha256': file_hash['sha256'],
            'modified': datetime.fromtimestamp(os.path.getmtime(exe_path)).strftime('%Y-%m-%d %H:%M:%S')
        }
        
        with open(exe_path, 'rb') as f:
            header = f.read(2048)
            
            self._detect_packer(header, f)
            self._detect_python_version(header, f)
            self._detect_build_method(header, f)
            self._detect_encryption(header, f)
            self._detect_obfuscation(header, f)
        
        return self.exe_info
    
    def _calculate_hash(self, exe_path):
        md5_hash = hashlib.md5()
        sha256_hash = hashlib.sha256()
        
        with open(exe_path, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                md5_hash.update(chunk)
                sha256_hash.update(chunk)
        
        return {
            'md5': md5_hash.hexdigest(),
            'sha256': sha256_hash.hexdigest()
        }
    
    def _detect_packer(self, header, file_obj):
        pyinstaller_markers = [
            b'MEI\x00',
            b'MEIPASS',
            b'PyInstaller',
            b'PYZ-00',
            b'PYZ\x00PK',
            b'\x93UNINSTALLER'
        ]
        
        py2exe_markers = [
            b'py2exe',
            b'P2EXE',
            b'PYTHONSCRIPT'
        ]
        
        cx_freeze_markers = [
            b'cx_Freeze',
            b'CXFREEZE'
        ]
        
        nuitka_markers = [
            b'nuitka',
            b'NUITKA'
        ]
        
        file_obj.seek(0)
        full_content = file_obj.read(100000)
        
        if any(marker in full_content for marker in pyinstaller_markers):
            self.packer_type = "PyInstaller"
            self.exe_info['packer'] = "PyInstaller"
            
            if b'PyInstaller Bootloader' in full_content:
                self.exe_info['packer_detail'] = "PyInstaller with Bootloader"
            else:
                self.exe_info['packer_detail'] = "PyInstaller Standard"
                
        elif any(marker in full_content for marker in py2exe_markers):
            self.packer_type = "py2exe"
            self.exe_info['packer'] = "py2exe"
            
        elif any(marker in full_content for marker in cx_freeze_markers):
            self.packer_type = "cx_Freeze"
            self.exe_info['packer'] = "cx_Freeze"
            
        elif any(marker in full_content for marker in nuitka_markers):
            self.packer_type = "Nuitka"
            self.exe_info['packer'] = "Nuitka"
            
        else:
            self.packer_type = "Unknown"
            self.exe_info['packer'] = "Unknown/Custom"
        
        file_obj.seek(0)
    
    def _detect_python_version(self, header, file_obj):
        file_obj.seek(0)
        content = file_obj.read(50000)
        
        version_markers = {
            b'python27': '2.7',
            b'python36': '3.6',
            b'python37': '3.7',
            b'python38': '3.8',
            b'python39': '3.9',
            b'python310': '3.10',
            b'python311': '3.11',
            b'python3.7': '3.7',
            b'python3.8': '3.8',
            b'python3.9': '3.9',
            b'python3.10': '3.10',
            b'python3.11': '3.11',
        }
        
        for marker, version in version_markers.items():
            if marker in content.lower():
                self.python_version = version
                self.exe_info['python_version'] = version
                break
        
        if self.python_version == "Unknown":
            self.exe_info['python_version'] = "Unknown (2.x-3.11)"
        
        file_obj.seek(0)
    
    def _detect_build_method(self, header, file_obj):
        file_obj.seek(0)
        content = file_obj.read(20000)
        
        if b'--onefile' in content or b'onefile' in content.lower():
            self.build_method = "One-File Mode"
        elif b'--onedir' in content or b'onedir' in content.lower():
            self.build_method = "One-Directory Mode"
        else:
            if self.packer_type == "PyInstaller":
                file_size = os.path.getsize(self.exe_info['path'])
                if file_size > 5 * 1024 * 1024:
                    self.build_method = "One-File Mode (Detected)"
                else:
                    self.build_method = "One-Directory Mode (Detected)"
            else:
                self.build_method = "Standard Build"
        
        self.exe_info['build_method'] = self.build_method
        
        if b'--windowed' in content or b'--noconsole' in content:
            self.exe_info['console'] = "Windowed (No Console)"
        else:
            self.exe_info['console'] = "Console Mode"
        
        file_obj.seek(0)
    
    def _detect_encryption(self, header, file_obj):
        file_obj.seek(0)
        sample = file_obj.read(5000)
        
        entropy = self._calculate_entropy(sample)
        
        if entropy > 7.5:
            self.encryption_level = "Strong"
        elif entropy > 6.5:
            self.encryption_level = "Medium"
        elif entropy > 5.5:
            self.encryption_level = "Weak"
        else:
            self.encryption_level = "None"
        
        self.exe_info['encryption'] = self.encryption_level
        self.exe_info['entropy'] = round(entropy, 2)
        
        file_obj.seek(0)
    
    def _detect_obfuscation(self, header, file_obj):
        file_obj.seek(0)
        content = file_obj.read(50000)
        
        obfuscation_indicators = [
            b'pyarmor',
            b'cython',
            b'obfuscate',
            b'encrypted',
            b'protected'
        ]
        
        self.obfuscation_detected = any(indicator in content.lower() for indicator in obfuscation_indicators)
        self.exe_info['obfuscated'] = "Yes" if self.obfuscation_detected else "No"
        
        file_obj.seek(0)
    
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
    
    def get_detailed_report(self):
        report = []
        report.append("=" * 70)
        report.append("EXE ANALYSIS REPORT")
        report.append("=" * 70)
        report.append(f"File Path: {self.exe_info.get('path', 'Unknown')}")
        report.append(f"File Size: {self.exe_info.get('size_mb', 0)} MB ({self.exe_info.get('size', 0):,} bytes)")
        report.append(f"Modified: {self.exe_info.get('modified', 'Unknown')}")
        report.append(f"MD5: {self.exe_info.get('md5', 'Unknown')}")
        report.append(f"SHA-256: {self.exe_info.get('sha256', 'Unknown')}")
        report.append("")
        report.append("BUILD INFORMATION:")
        report.append(f"  Packer: {self.exe_info.get('packer', 'Unknown')}")
        report.append(f"  Python Version: {self.exe_info.get('python_version', 'Unknown')}")
        report.append(f"  Build Method: {self.exe_info.get('build_method', 'Unknown')}")
        report.append(f"  Console Mode: {self.exe_info.get('console', 'Unknown')}")
        report.append("")
        report.append("SECURITY ANALYSIS:")
        report.append(f"  Encryption Level: {self.exe_info.get('encryption', 'None')}")
        report.append(f"  Entropy Score: {self.exe_info.get('entropy', 0)}/8.0")
        report.append(f"  Obfuscation: {self.exe_info.get('obfuscated', 'No')}")
        report.append("=" * 70)
        
        return "\n".join(report)
