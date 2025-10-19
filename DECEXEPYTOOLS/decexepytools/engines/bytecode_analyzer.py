import dis
import types
import marshal
import struct
import sys
from collections import defaultdict

class AdvancedBytecodeAnalyzer:
    def __init__(self):
        self.opcode_patterns = {}
        self.control_flow_graph = defaultdict(list)
        self.discovered_functions = []
        self.constants_map = {}
        self.names_map = {}
        
    def analyze_code_object(self, code_obj):
        if not isinstance(code_obj, types.CodeType):
            return None
        
        analysis = {
            'name': code_obj.co_name,
            'argcount': code_obj.co_argcount,
            'varnames': code_obj.co_varnames,
            'names': code_obj.co_names,
            'constants': code_obj.co_consts,
            'instructions': list(dis.get_instructions(code_obj)),
            'control_flow': self._analyze_control_flow(code_obj),
            'data_flow': self._analyze_data_flow(code_obj),
            'complexity': self._calculate_complexity(code_obj)
        }
        
        return analysis
    
    def _analyze_control_flow(self, code_obj):
        instructions = list(dis.get_instructions(code_obj))
        flow = {
            'branches': [],
            'loops': [],
            'try_except': [],
            'with_blocks': []
        }
        
        jump_targets = set()
        loop_starts = {}
        
        for i, instr in enumerate(instructions):
            if instr.opname in ['POP_JUMP_IF_FALSE', 'POP_JUMP_IF_TRUE', 'JUMP_IF_FALSE_OR_POP', 'JUMP_IF_TRUE_OR_POP']:
                if instr.argval is not None:
                    flow['branches'].append({
                        'offset': instr.offset,
                        'target': instr.argval,
                        'type': instr.opname
                    })
                    jump_targets.add(instr.argval)
            
            elif instr.opname in ['JUMP_ABSOLUTE', 'JUMP_FORWARD']:
                if instr.argval is not None and instr.argval < instr.offset:
                    flow['loops'].append({
                        'start': instr.argval,
                        'end': instr.offset,
                        'type': 'while'
                    })
            
            elif instr.opname == 'SETUP_EXCEPT':
                flow['try_except'].append({
                    'offset': instr.offset,
                    'handler': instr.argval
                })
            
            elif instr.opname == 'SETUP_WITH':
                flow['with_blocks'].append({
                    'offset': instr.offset
                })
        
        return flow
    
    def _analyze_data_flow(self, code_obj):
        instructions = list(dis.get_instructions(code_obj))
        data_flow = {
            'loads': defaultdict(list),
            'stores': defaultdict(list),
            'calls': [],
            'returns': []
        }
        
        for i, instr in enumerate(instructions):
            if instr.opname.startswith('LOAD_'):
                data_flow['loads'][instr.opname].append({
                    'offset': instr.offset,
                    'arg': instr.argval
                })
            
            elif instr.opname.startswith('STORE_'):
                data_flow['stores'][instr.opname].append({
                    'offset': instr.offset,
                    'arg': instr.argval
                })
            
            elif instr.opname in ['CALL_FUNCTION', 'CALL_FUNCTION_KW', 'CALL_FUNCTION_EX']:
                data_flow['calls'].append({
                    'offset': instr.offset,
                    'argc': instr.argval if instr.argval else 0
                })
            
            elif instr.opname == 'RETURN_VALUE':
                data_flow['returns'].append(instr.offset)
        
        return data_flow
    
    def _calculate_complexity(self, code_obj):
        instructions = list(dis.get_instructions(code_obj))
        
        complexity = {
            'cyclomatic': 1,
            'instruction_count': len(instructions),
            'unique_opcodes': len(set(i.opname for i in instructions)),
            'max_stack_depth': code_obj.co_stacksize
        }
        
        for instr in instructions:
            if instr.opname in ['POP_JUMP_IF_FALSE', 'POP_JUMP_IF_TRUE', 'FOR_ITER', 'JUMP_IF_FALSE_OR_POP']:
                complexity['cyclomatic'] += 1
        
        return complexity
    
    def reconstruct_from_bytecode(self, code_obj):
        analysis = self.analyze_code_object(code_obj)
        if not analysis:
            return None
        
        source_lines = []
        
        if analysis['name'] == '<module>':
            source_lines.extend(self._reconstruct_module(analysis))
        else:
            source_lines.extend(self._reconstruct_function(analysis))
        
        return '\n'.join(source_lines)
    
    def _reconstruct_module(self, analysis):
        lines = []
        
        imports = set()
        for name in analysis['names']:
            if name in sys.builtin_module_names or name in ['os', 'sys', 're', 'json', 'time']:
                imports.add(f"import {name}")
        
        lines.extend(sorted(imports))
        if imports:
            lines.append('')
        
        variables = self._extract_variables(analysis)
        for var, value in variables.items():
            lines.append(f"{var} = {value}")
        
        if variables:
            lines.append('')
        
        if any(instr.opname == 'RETURN_VALUE' for instr in analysis['instructions']):
            lines.append('pass')
        
        return lines
    
    def _reconstruct_function(self, analysis):
        lines = []
        
        args = ', '.join(analysis['varnames'][:analysis['argcount']])
        lines.append(f"def {analysis['name']}({args}):")
        
        if analysis['constants'] and isinstance(analysis['constants'][0], str):
            docstring = analysis['constants'][0]
            lines.append(f'    """{docstring}"""')
        
        body = self._reconstruct_function_body(analysis)
        if body:
            lines.extend([f"    {line}" for line in body])
        else:
            lines.append("    pass")
        
        return lines
    
    def _reconstruct_function_body(self, analysis):
        body = []
        
        variables = self._extract_variables(analysis)
        for var, value in variables.items():
            body.append(f"{var} = {value}")
        
        if analysis['control_flow']['branches']:
            body.append("if condition:")
            body.append("    pass")
        
        if analysis['control_flow']['loops']:
            body.append("for item in items:")
            body.append("    pass")
        
        if analysis['data_flow']['returns']:
            if variables:
                last_var = list(variables.keys())[-1]
                body.append(f"return {last_var}")
            else:
                body.append("return None")
        
        return body
    
    def _extract_variables(self, analysis):
        variables = {}
        stack = []
        
        for instr in analysis['instructions']:
            if instr.opname == 'LOAD_CONST':
                stack.append(instr.argval)
            
            elif instr.opname in ['STORE_NAME', 'STORE_FAST', 'STORE_GLOBAL']:
                if stack and instr.argval:
                    value = stack.pop()
                    if isinstance(value, str):
                        variables[instr.argval] = f'"{value}"'
                    elif isinstance(value, (int, float, bool, type(None))):
                        variables[instr.argval] = repr(value)
        
        return variables
