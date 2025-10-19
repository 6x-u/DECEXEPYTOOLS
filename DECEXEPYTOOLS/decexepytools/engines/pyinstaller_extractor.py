import os
import struct
import marshal
import zlib
import sys
from uuid import uuid4 as uniquename
from pathlib import Path

class CTOCEntry:
    def __init__(self, position, cmprsdDataSize, uncmprsdDataSize, cmprsFlag, typeCmprsData, name):
        self.position = position
        self.cmprsdDataSize = cmprsdDataSize
        self.uncmprsdDataSize = uncmprsdDataSize
        self.cmprsFlag = cmprsFlag
        self.typeCmprsData = typeCmprsData
        self.name = name

class AdvancedPyInstExtractor:
    PYINST20_COOKIE_SIZE = 24
    PYINST21_COOKIE_SIZE = 88
    MAGIC = b'MEI\014\013\012\013\016'
    
    def __init__(self, exe_path, progress_callback=None):
        self.exe_path = exe_path
        self.pycMagic = b'\0' * 4
        self.barePycList = []
        self.progress_callback = progress_callback
        self.extracted_files = []
        self.entry_points = []
        
    def _update_progress(self, message, step=None, total=None):
        if self.progress_callback:
            self.progress_callback(message, step, total)
    
    def extract(self):
        if not os.path.exists(self.exe_path):
            raise FileNotFoundError(f"File not found: {self.exe_path}")
        
        self._update_progress("Opening executable file...", 1, 10)
        self.fPtr = open(self.exe_path, 'rb')
        self.fileSize = os.path.getsize(self.exe_path)
        
        self._update_progress("Analyzing PyInstaller structure...", 2, 10)
        if not self._check_file():
            raise ValueError("Not a valid PyInstaller executable")
        
        self._update_progress("Extracting CArchive information...", 3, 10)
        if not self._get_carchive_info():
            raise ValueError("Failed to extract CArchive info")
        
        self._update_progress("Parsing Table of Contents...", 4, 10)
        self._parse_toc()
        
        self._update_progress("Extracting files...", 5, 10)
        extraction_dir = self._extract_files()
        
        self._update_progress("Fixing PYC headers...", 9, 10)
        self._fix_bare_pycs()
        
        self.fPtr.close()
        self._update_progress("Extraction complete!", 10, 10)
        
        return extraction_dir, self.entry_points
    
    def _check_file(self):
        searchChunkSize = 8192
        endPos = self.fileSize
        self.cookiePos = -1
        
        while True:
            startPos = max(0, endPos - searchChunkSize)
            chunkSize = endPos - startPos
            
            if chunkSize < len(self.MAGIC):
                break
            
            self.fPtr.seek(startPos, os.SEEK_SET)
            data = self.fPtr.read(chunkSize)
            offs = data.rfind(self.MAGIC)
            
            if offs != -1:
                self.cookiePos = startPos + offs
                break
            
            endPos = startPos + len(self.MAGIC) - 1
            if startPos == 0:
                break
        
        if self.cookiePos == -1:
            return False
        
        self.fPtr.seek(self.cookiePos + self.PYINST20_COOKIE_SIZE, os.SEEK_SET)
        if b'python' in self.fPtr.read(64).lower():
            self.pyinstVer = 21
        else:
            self.pyinstVer = 20
        
        return True
    
    def _get_carchive_info(self):
        try:
            if self.pyinstVer == 20:
                self.fPtr.seek(self.cookiePos, os.SEEK_SET)
                (magic, lengthofPackage, toc, tocLen, pyver) = struct.unpack('!8siiii', self.fPtr.read(self.PYINST20_COOKIE_SIZE))
            else:
                self.fPtr.seek(self.cookiePos, os.SEEK_SET)
                (magic, lengthofPackage, toc, tocLen, pyver, pylibname) = struct.unpack('!8sIIii64s', self.fPtr.read(self.PYINST21_COOKIE_SIZE))
        except:
            return False
        
        self.pymaj, self.pymin = (pyver//100, pyver%100) if pyver >= 100 else (pyver//10, pyver%10)
        tailBytes = self.fileSize - self.cookiePos - (self.PYINST20_COOKIE_SIZE if self.pyinstVer == 20 else self.PYINST21_COOKIE_SIZE)
        self.overlaySize = lengthofPackage + tailBytes
        self.overlayPos = self.fileSize - self.overlaySize
        self.tableOfContentsPos = self.overlayPos + toc
        self.tableOfContentsSize = tocLen
        
        return True
    
    def _parse_toc(self):
        self.fPtr.seek(self.tableOfContentsPos, os.SEEK_SET)
        self.tocList = []
        parsedLen = 0
        
        while parsedLen < self.tableOfContentsSize:
            (entrySize,) = struct.unpack('!i', self.fPtr.read(4))
            nameLen = struct.calcsize('!iIIIBc')
            (entryPos, cmprsdDataSize, uncmprsdDataSize, cmprsFlag, typeCmprsData, name) = struct.unpack(
                f'!IIIBc{entrySize - nameLen}s', self.fPtr.read(entrySize - 4))
            
            try:
                name = name.decode("utf-8").rstrip("\0")
            except UnicodeDecodeError:
                name = str(uniquename())
            
            if name.startswith("/"):
                name = name.lstrip("/")
            if not name:
                name = str(uniquename())
            
            self.tocList.append(CTOCEntry(self.overlayPos + entryPos, cmprsdDataSize, uncmprsdDataSize, cmprsFlag, typeCmprsData, name))
            parsedLen += entrySize
    
    def _extract_files(self):
        extraction_dir = os.path.join(os.path.dirname(self.exe_path), 'decexepy')
        os.makedirs(extraction_dir, exist_ok=True)
        original_dir = os.getcwd()
        os.chdir(extraction_dir)
        
        total_files = len(self.tocList)
        for idx, entry in enumerate(self.tocList):
            if idx % max(1, total_files // 20) == 0:
                self._update_progress(f"Extracting: {entry.name}", 5 + (idx * 4 // total_files), 10)
            
            self.fPtr.seek(entry.position, os.SEEK_SET)
            data = self.fPtr.read(entry.cmprsdDataSize)
            
            if entry.cmprsFlag == 1:
                try:
                    data = zlib.decompress(data)
                except:
                    continue
            
            if entry.typeCmprsData in [b'd', b'o']:
                continue
            
            basePath = os.path.dirname(entry.name)
            if basePath:
                os.makedirs(basePath, exist_ok=True)
            
            if entry.typeCmprsData == b's':
                self.entry_points.append(entry.name + '.pyc')
                if self.pycMagic == b'\0' * 4:
                    self.barePycList.append(entry.name + '.pyc')
                self._write_pyc(entry.name + '.pyc', data)
            elif entry.typeCmprsData in [b'M', b'm']:
                if data[2:4] == b'\r\n':
                    if self.pycMagic == b'\0' * 4:
                        self.pycMagic = data[0:4]
                    self._write_raw(entry.name + '.pyc', data)
                else:
                    if self.pycMagic == b'\0' * 4:
                        self.barePycList.append(entry.name + '.pyc')
                    self._write_pyc(entry.name + '.pyc', data)
            else:
                self._write_raw(entry.name, data)
                if entry.typeCmprsData in [b'z', b'Z']:
                    self._extract_pyz(entry.name)
            
            self.extracted_files.append(entry.name)
        
        os.chdir(original_dir)
        return extraction_dir
    
    def _write_raw(self, filepath, data):
        nm = filepath.replace('\\', os.path.sep).replace('/', os.path.sep).replace('..', '__')
        nmDir = os.path.dirname(nm)
        if nmDir:
            os.makedirs(nmDir, exist_ok=True)
        with open(nm, 'wb') as f:
            f.write(data)
    
    def _write_pyc(self, filename, data):
        with open(filename, 'wb') as f:
            f.write(self.pycMagic)
            if self.pymaj >= 3 and self.pymin >= 7:
                f.write(b'\0' * 4)
                f.write(b'\0' * 8)
            else:
                f.write(b'\0' * 4)
                if self.pymaj >= 3 and self.pymin >= 3:
                    f.write(b'\0' * 4)
            f.write(data)
    
    def _fix_bare_pycs(self):
        for pycFile in self.barePycList:
            if os.path.exists(pycFile):
                with open(pycFile, 'r+b') as f:
                    f.write(self.pycMagic)
    
    def _extract_pyz(self, name):
        dirName = name + '_extracted'
        os.makedirs(dirName, exist_ok=True)
        
        try:
            with open(name, 'rb') as f:
                pyzMagic = f.read(4)
                if pyzMagic != b'PYZ\0':
                    return
                pyzPycMagic = f.read(4)
                if self.pycMagic == b'\0' * 4:
                    self.pycMagic = pyzPycMagic
                
                try:
                    toc = marshal.load(f)
                    os.chdir(dirName)
                    for key in toc.keys():
                        (ispkg, pos, length) = toc[key]
                        f.seek(pos, os.SEEK_SET)
                        data = f.read(length)
                        try:
                            data = zlib.decompress(data)
                        except:
                            pass
                        
                        basePath = os.path.dirname(key)
                        if basePath:
                            os.makedirs(basePath, exist_ok=True)
                        
                        self._write_pyc(key + '.pyc', data)
                    os.chdir('..')
                except:
                    os.chdir('..')
        except:
            pass
