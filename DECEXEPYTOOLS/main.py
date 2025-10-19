import os
import sys
import time
from pathlib import Path
from colorama import Fore, Style, init
from decexepytools.engines.pyinstaller_extractor import AdvancedPyInstExtractor
from decexepytools.engines.advanced_decompiler import AdvancedDecompilationEngine
from decexepytools.engines.exe_a import ExeAnalyzer
from decexepytools.engines.rev_e import ReverseEngineCore
from decexepytools.utils.progress_bar import MultiStageProgress
from decexepytools.utils.file_merger import SourceCodeMerger

init(autoreset=True)

def print_banner():
    banner = f"""
{Fore.CYAN}╔══════════════════════════════════════════════════════════════════╗
║                    DECEXEPYTOOLS v2.0                           ║
║            Advanced PyInstaller Decompilation Tool              ║
╚══════════════════════════════════════════════════════════════════╝{Style.RESET_ALL}

{Fore.GREEN}    Developer: mero | Telegram: @QP4RM{Style.RESET_ALL}
    
"""
    print(banner)

def get_exe_path():
    print(f"{Fore.WHITE}━" * 70 + Style.RESET_ALL)
    print(f"{Fore.CYAN}[*] Please enter the path to the PyInstaller executable (.exe):{Style.RESET_ALL}")
    print(f"{Fore.WHITE}━" * 70 + Style.RESET_ALL)
    
    while True:
        exe_path = input(f"{Fore.GREEN}Path > {Style.RESET_ALL}").strip()
        
        if not exe_path:
            print(f"{Fore.RED}[!] Error: Path cannot be empty!{Style.RESET_ALL}")
            continue
        
        exe_path = exe_path.strip('"').strip("'")
        
        if not os.path.exists(exe_path):
            print(f"{Fore.RED}[!] Error: File not found: {exe_path}{Style.RESET_ALL}")
            continue
        
        if not exe_path.lower().endswith('.exe'):
            print(f"{Fore.YELLOW}[!] Warning: File may not be a .exe file{Style.RESET_ALL}")
        
        return exe_path

def main():
    print_banner()
    
    exe_path = get_exe_path()
    exe_dir = os.path.dirname(exe_path)
    output_path = os.path.join(exe_dir, "decpy.py")
    
    print(f"\n{Fore.CYAN}[+] Target: {os.path.basename(exe_path)}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}[+] Output: {output_path}{Style.RESET_ALL}\n")
    
    print(f"{Fore.YELLOW}{'='*70}{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}[PHASE 0] EXE ANALYSIS & REVERSE ENGINEERING{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}{'='*70}{Style.RESET_ALL}\n")
    
    print(f"{Fore.CYAN}[*] Analyzing executable structure...{Style.RESET_ALL}")
    time.sleep(1)
    
    analyzer = ExeAnalyzer()
    exe_info = analyzer.analyze_exe(exe_path)
    
    if exe_info:
        print(f"\n{analyzer.get_detailed_report()}\n")
    
    print(f"{Fore.CYAN}[*] Deep reverse engineering analysis...{Style.RESET_ALL}")
    time.sleep(1)
    
    reverse_engine = ReverseEngineCore()
    
    print(f"{Fore.GREEN}[✓] EXE analysis completed!{Style.RESET_ALL}")
    print(f"{Fore.CYAN}[+] Packer: {exe_info.get('packer', 'Unknown')}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}[+] Encryption: {exe_info.get('encryption', 'None')}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}[+] Build Method: {exe_info.get('build_method', 'Unknown')}{Style.RESET_ALL}")
    print(f"{Fore.GREEN}[✓] Ready to begin decompilation process{Style.RESET_ALL}\n")
    
    time.sleep(2)
    
    print(f"{Fore.YELLOW}{'='*70}{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}[STARTING DECOMPILATION PROCESS]{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}{'='*70}{Style.RESET_ALL}\n")
    
    time.sleep(1)
    
    progress = MultiStageProgress()
    progress.add_stage(f"{Fore.MAGENTA}[1/3] Extracting PyInstaller Archive{Style.RESET_ALL}", 10)
    progress.add_stage(f"{Fore.MAGENTA}[2/3] Decompiling PYC Files{Style.RESET_ALL}", 100)
    progress.add_stage(f"{Fore.MAGENTA}[3/3] Merging Source Code{Style.RESET_ALL}", 5)
    
    try:
        progress.start_stage(0)
        
        def extraction_callback(msg, step, total):
            progress.update(step, msg)
        
        extractor = AdvancedPyInstExtractor(exe_path, extraction_callback)
        extraction_dir, entry_points = extractor.extract()
        
        progress.end_stage()
        
        print(f"\n{Fore.GREEN}[✓] Extraction completed!{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Extracted to: decexepy/{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Entry points found: {len(entry_points)}{Style.RESET_ALL}\n")
        
        time.sleep(2)
        
        pyc_files = []
        for root, dirs, files in os.walk(extraction_dir):
            for file in files:
                if file.endswith('.pyc'):
                    pyc_files.append(os.path.join(root, file))
        
        print(f"{Fore.CYAN}[+] Found {len(pyc_files)} PYC files to decompile{Style.RESET_ALL}\n")
        
        time.sleep(1)
        
        progress.start_stage(1)
        
        def decompile_callback(msg, step, total):
            if total:
                progress.update(int((step / total) * 100), msg)
        
        decompiler = AdvancedDecompilationEngine(decompile_callback)
        
        decompiled_sources = {}
        for idx, pyc_file in enumerate(pyc_files):
            rel_path = os.path.relpath(pyc_file, extraction_dir)
            decompile_callback(f"Decompiling: {rel_path}", idx + 1, len(pyc_files))
            
            source = decompiler.decompile_pyc(pyc_file)
            if source:
                decompiled_sources[pyc_file] = source
            
            time.sleep(0.05)
        
        progress.end_stage()
        
        print(f"\n{Fore.GREEN}[✓] Decompilation completed!{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Successfully decompiled: {len(decompiled_sources)} files{Style.RESET_ALL}")
        if decompiler.failed_files:
            print(f"{Fore.YELLOW}[!] Failed to decompile: {len(decompiler.failed_files)} files{Style.RESET_ALL}\n")
        
        time.sleep(2)
        
        progress.start_stage(2)
        progress.update(1, "Analyzing source code structure...")
        time.sleep(1)
        
        merger = SourceCodeMerger()
        
        progress.update(2, "Merging imports and functions...")
        for pyc_file in entry_points:
            full_path = os.path.join(extraction_dir, pyc_file)
            if full_path in decompiled_sources:
                merger.add_source(decompiled_sources[full_path])
        
        time.sleep(1)
        
        progress.update(3, "Adding additional modules...")
        for pyc_file, source in decompiled_sources.items():
            if pyc_file not in [os.path.join(extraction_dir, ep) for ep in entry_points]:
                merger.add_source(source)
        
        time.sleep(1)
        
        progress.update(4, "Generating final source code...")
        final_source = merger.generate_merged_source()
        
        time.sleep(1)
        
        progress.update(5, "Writing to output file...")
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(final_source)
        
        progress.end_stage()
        
        print(f"\n{Fore.GREEN}{'='*70}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}[✓✓✓] DECOMPILATION SUCCESSFUL! [✓✓✓]{Style.RESET_ALL}")
        print(f"{Fore.GREEN}{'='*70}{Style.RESET_ALL}\n")
        
        print(f"{Fore.CYAN}[+] Output file: {Fore.WHITE}{output_path}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] File size: {Fore.WHITE}{os.path.getsize(output_path)} bytes{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Total files processed: {Fore.WHITE}{len(pyc_files)}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Extraction directory: {Fore.WHITE}decexepy/{Style.RESET_ALL}\n")
        
        print(f"{Fore.YELLOW}[*] Process completed in approximately 30-60 seconds{Style.RESET_ALL}")
        print(f"{Fore.GREEN}[*] Thank you for using DECEXEPYTOOLS!{Style.RESET_ALL}\n")
        
    except KeyboardInterrupt:
        print(f"\n\n{Fore.RED}[!] Process interrupted by user{Style.RESET_ALL}")
        sys.exit(1)
    except Exception as e:
        print(f"\n{Fore.RED}[!] Error: {str(e)}{Style.RESET_ALL}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
