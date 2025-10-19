from tqdm import tqdm
from colorama import Fore, Style, init

init(autoreset=True)

class AdvancedProgressBar:
    def __init__(self, total_steps=10, desc="Processing"):
        self.total_steps = total_steps
        self.current_step = 0
        self.desc = desc
        self.pbar = None
    
    def start(self):
        self.pbar = tqdm(total=self.total_steps, desc=self.desc, bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}]')
    
    def update(self, step=None, message=None):
        if self.pbar:
            if step is not None:
                self.pbar.n = step
            else:
                self.pbar.update(1)
            
            if message:
                self.pbar.set_description(f"{Fore.CYAN}{message}{Style.RESET_ALL}")
            
            self.pbar.refresh()
    
    def close(self):
        if self.pbar:
            self.pbar.close()

class MultiStageProgress:
    def __init__(self):
        self.stages = []
        self.current_stage = None
    
    def add_stage(self, name, total_steps):
        self.stages.append({'name': name, 'total': total_steps, 'current': 0})
    
    def start_stage(self, stage_index):
        if 0 <= stage_index < len(self.stages):
            stage = self.stages[stage_index]
            self.current_stage = AdvancedProgressBar(stage['total'], stage['name'])
            self.current_stage.start()
    
    def update(self, step=None, message=None):
        if self.current_stage:
            self.current_stage.update(step, message)
    
    def end_stage(self):
        if self.current_stage:
            self.current_stage.close()
            self.current_stage = None
