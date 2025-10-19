import time
from colorama import Fore, Style, init

init(autoreset=True)

def show_info():
    banner = f"""
{Fore.CYAN}╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║              ██████╗ ███████╗ ██████╗███████╗██╗  ██╗███████╗   ║
║              ██╔══██╗██╔════╝██╔════╝██╔════╝╚██╗██╔╝██╔════╝   ║
║              ██║  ██║█████╗  ██║     █████╗   ╚███╔╝ █████╗     ║
║              ██║  ██║██╔══╝  ██║     ██╔══╝   ██╔██╗ ██╔══╝     ║
║              ██████╔╝███████╗╚██████╗███████╗██╔╝ ██╗███████╗   ║
║              ╚═════╝ ╚══════╝ ╚═════╝╚══════╝╚═╝  ╚═╝╚══════╝   ║
║                                                                  ║
║          ██████╗ ██╗   ██╗████████╗ ██████╗  ██████╗ ██╗        ║
║          ██╔══██╗╚██╗ ██╔╝╚══██╔══╝██╔═══██╗██╔═══██╗██║        ║
║          ██████╔╝ ╚████╔╝    ██║   ██║   ██║██║   ██║██║        ║
║          ██╔═══╝   ╚██╔╝     ██║   ██║   ██║██║   ██║██║        ║
║          ██║        ██║      ██║   ╚██████╔╝╚██████╔╝███████╗   ║
║          ╚═╝        ╚═╝      ╚═╝    ╚═════╝  ╚═════╝ ╚══════╝   ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝{Style.RESET_ALL}

{Fore.GREEN}    Advanced PyInstaller Executable Decompilation Tool v2.0{Style.RESET_ALL}
{Fore.YELLOW}    Developer: mero | Telegram: @QP4RM{Style.RESET_ALL}
    
"""
    print(banner)
    
    print(f"{Fore.CYAN}{'='*70}{Style.RESET_ALL}")
    print(f"{Fore.GREEN}[✓] Tool is ready to use!{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'='*70}{Style.RESET_ALL}\n")
    
    print(f"{Fore.YELLOW}USAGE:{Style.RESET_ALL}")
    print(f"{Fore.WHITE}   python main.py{Style.RESET_ALL}\n")
    
    print(f"{Fore.YELLOW}FEATURES:{Style.RESET_ALL}")
    features = [
        "Advanced PyInstaller extraction engine",
        "Powerful PYC decompilation (Python 2.0 - 3.11+)",
        "Custom bytecode analysis",
        "Intelligent source code merging",
        "Professional progress tracking",
        "30-60 seconds processing time"
    ]
    
    for feature in features:
        print(f"{Fore.GREEN}   [+]{Style.RESET_ALL} {feature}")
    
    print(f"\n{Fore.YELLOW}OUTPUT:{Style.RESET_ALL}")
    print(f"{Fore.WHITE}   - decpy.py (merged source code){Style.RESET_ALL}")
    print(f"{Fore.WHITE}   - decexepy/ directory (all files){Style.RESET_ALL}\n")
    
    print(f"{Fore.YELLOW}DEVELOPER:{Style.RESET_ALL}")
    print(f"{Fore.WHITE}   Name: mero{Style.RESET_ALL}")
    print(f"{Fore.WHITE}   Contact: @QP4RM (Telegram){Style.RESET_ALL}\n")
    
    print(f"{Fore.CYAN}{'='*70}{Style.RESET_ALL}")
    print(f"{Fore.GREEN}[*] Ready to decompile PyInstaller executables!{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'='*70}{Style.RESET_ALL}\n")
    
    print(f"{Fore.YELLOW}[!] This console will remain open. Run 'python main.py' to start.{Style.RESET_ALL}\n")
    
    while True:
        time.sleep(10)

if __name__ == "__main__":
    show_info()
