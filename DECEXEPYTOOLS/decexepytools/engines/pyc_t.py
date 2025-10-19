import dis
import types
import marshal
import struct
import sys
from typing import Optional, Dict, List, Tuple, Any

class PycTranslator:
    PYTHON_MAGIC_NUMBERS = {
        20121: (1, 5), 50428: (1, 6), 50823: (2, 0), 60202: (2, 1),
        60717: (2, 2), 62011: (2, 3), 62041: (2, 4), 62051: (2, 4),
        62061: (2, 4), 62071: (2, 5), 62081: (2, 5), 62091: (2, 5),
        62092: (2, 5), 62101: (2, 5), 62111: (2, 5), 62121: (2, 5),
        62131: (2, 5), 62151: (2, 5), 62161: (2, 5), 62171: (2, 5),
        62181: (2, 5), 62191: (2, 5), 62201: (2, 5), 62211: (2, 5),
        3000: (3, 0), 3010: (3, 0), 3020: (3, 0), 3030: (3, 0),
        3040: (3, 0), 3050: (3, 0), 3060: (3, 0), 3061: (3, 0),
        3071: (3, 0), 3081: (3, 0), 3091: (3, 0), 3101: (3, 0),
        3103: (3, 0), 3111: (3, 0), 3131: (3, 0), 3141: (3, 1),
        3151: (3, 1), 3160: (3, 2), 3170: (3, 2), 3180: (3, 2),
        3190: (3, 3), 3200: (3, 3), 3210: (3, 3), 3220: (3, 3),
        3230: (3, 3), 3250: (3, 4), 3260: (3, 4), 3270: (3, 4),
        3280: (3, 4), 3290: (3, 4), 3300: (3, 4), 3310: (3, 4),
        3320: (3, 5), 3330: (3, 5), 3340: (3, 5), 3350: (3, 5),
        3351: (3, 5), 3360: (3, 6), 3361: (3, 6), 3370: (3, 6),
        3371: (3, 6), 3372: (3, 6), 3373: (3, 6), 3375: (3, 6),
        3376: (3, 6), 3377: (3, 6), 3378: (3, 6), 3379: (3, 6),
        3390: (3, 6), 3391: (3, 6), 3392: (3, 6), 3393: (3, 6),
        3394: (3, 6), 3400: (3, 7), 3401: (3, 7), 3410: (3, 7),
        3411: (3, 7), 3412: (3, 7), 3413: (3, 7), 3420: (3, 8),
        3421: (3, 8), 3422: (3, 8), 3423: (3, 8), 3424: (3, 8),
        3425: (3, 8), 3430: (3, 9), 3431: (3, 9), 3432: (3, 9),
        3433: (3, 9), 3434: (3, 9), 3435: (3, 9), 3436: (3, 9),
        3437: (3, 9), 3438: (3, 9), 3439: (3, 9), 3450: (3, 10),
        3451: (3, 10), 3452: (3, 10), 3453: (3, 10), 3454: (3, 10),
        3455: (3, 10), 3460: (3, 10), 3461: (3, 10), 3462: (3, 10),
        3463: (3, 10), 3470: (3, 11), 3471: (3, 11), 3472: (3, 11),
        3473: (3, 11), 3474: (3, 11), 3475: (3, 11), 3476: (3, 11),
        3477: (3, 11), 3478: (3, 11), 3479: (3, 11), 3480: (3, 11),
        3481: (3, 11), 3482: (3, 11), 3483: (3, 11), 3484: (3, 11),
        3485: (3, 11), 3486: (3, 11), 3487: (3, 11), 3488: (3, 11),
        3489: (3, 11), 3490: (3, 11), 3491: (3, 11), 3492: (3, 11),
        3493: (3, 11), 3494: (3, 11),
    }
    
    def __init__(self):
        self.python_version = (3, 8)
        self.code_object = None
        self.source_lines = []
        self.imports = set()
        self.functions = []
        self.classes = []
        self.variables = {}
        
    def translate_pyc_file(self, pyc_path: str) -> Optional[str]:
        try:
            with open(pyc_path, 'rb') as f:
                magic_bytes = f.read(4)
                magic_int = struct.unpack('<H', magic_bytes[:2])[0]
                
                self.python_version = self.PYTHON_MAGIC_NUMBERS.get(magic_int, (3, 8))
                
                if self.python_version[0] >= 3 and self.python_version[1] >= 7:
                    flags = f.read(4)
                    hash_data = f.read(8)
                elif self.python_version[0] >= 3 and self.python_version[1] >= 3:
                    timestamp = f.read(4)
                    size = f.read(4)
                else:
                    timestamp = f.read(4)
                
                try:
                    self.code_object = marshal.load(f)
                except Exception:
                    return None
            
            if not isinstance(self.code_object, types.CodeType):
                return None
            
            source_code = self._translate_code_object(self.code_object)
            return source_code
            
        except Exception as e:
            return None
    
    def _translate_code_object(self, code_obj: types.CodeType) -> str:
        self.source_lines = []
        self.imports = set()
        self.functions = []
        
        self._extract_imports(code_obj)
        
        if self.imports:
            for imp in sorted(self.imports):
                self.source_lines.append(f"import {imp}")
            self.source_lines.append("")
        
        self._process_constants(code_obj)
        
        self._translate_instructions(code_obj)
        
        return "\n".join(self.source_lines)
    
    def _extract_imports(self, code_obj: types.CodeType):
        for name in code_obj.co_names:
            if name in sys.builtin_module_names:
                self.imports.add(name)
            elif name in ['os', 'sys', 're', 'json', 'time', 'datetime', 'pathlib', 
                          'collections', 'itertools', 'functools', 'typing', 'math']:
                self.imports.add(name)
        
        for const in code_obj.co_consts:
            if isinstance(const, types.CodeType):
                self._extract_imports(const)
    
    def _process_constants(self, code_obj: types.CodeType):
        for const in code_obj.co_consts:
            if isinstance(const, types.CodeType):
                func_code = self._translate_function(const)
                if func_code:
                    self.source_lines.extend(func_code)
                    self.source_lines.append("")
    
    def _translate_function(self, code_obj: types.CodeType) -> List[str]:
        lines = []
        
        if code_obj.co_name == '<module>':
            return []
        
        if code_obj.co_name == '<lambda>':
            return self._translate_lambda(code_obj)
        
        args = list(code_obj.co_varnames[:code_obj.co_argcount])
        kwonly_count = getattr(code_obj, 'co_kwonlyargcount', 0)
        
        if kwonly_count > 0:
            kwonly_args = list(code_obj.co_varnames[code_obj.co_argcount:code_obj.co_argcount + kwonly_count])
            args_str = ", ".join(args) + ", *, " + ", ".join(kwonly_args)
        else:
            args_str = ", ".join(args)
        
        lines.append(f"def {code_obj.co_name}({args_str}):")
        
        if code_obj.co_consts and isinstance(code_obj.co_consts[0], str):
            docstring = code_obj.co_consts[0]
            lines.append(f'    """{docstring}"""')
        
        body = self._translate_function_body(code_obj)
        if body:
            lines.extend([f"    {line}" if line else "" for line in body])
        else:
            lines.append("    pass")
        
        return lines
    
    def _translate_lambda(self, code_obj: types.CodeType) -> List[str]:
        args = ", ".join(code_obj.co_varnames[:code_obj.co_argcount])
        instructions = list(dis.get_instructions(code_obj))
        
        lambda_body = "None"
        for instr in instructions:
            if instr.opname == 'LOAD_CONST':
                lambda_body = repr(instr.argval)
                break
        
        return [f"lambda {args}: {lambda_body}"]
    
    def _translate_function_body(self, code_obj: types.CodeType) -> List[str]:
        body = []
        instructions = list(dis.get_instructions(code_obj))
        
        stack = []
        local_vars = {}
        i = 0
        
        while i < len(instructions):
            instr = instructions[i]
            
            if instr.opname == 'LOAD_CONST':
                stack.append(('const', instr.argval))
                
            elif instr.opname in ['LOAD_FAST', 'LOAD_NAME', 'LOAD_GLOBAL']:
                stack.append(('var', instr.argval))
                
            elif instr.opname in ['STORE_FAST', 'STORE_NAME', 'STORE_GLOBAL']:
                if stack:
                    value_type, value = stack.pop()
                    if value_type == 'const':
                        if isinstance(value, str):
                            local_vars[instr.argval] = f'"{value}"'
                        else:
                            local_vars[instr.argval] = repr(value)
                        body.append(f"{instr.argval} = {local_vars[instr.argval]}")
                    elif value_type == 'var':
                        body.append(f"{instr.argval} = {value}")
                    else:
                        body.append(f"{instr.argval} = {value}")
                        
            elif instr.opname in ['BINARY_ADD', 'BINARY_SUBTRACT', 'BINARY_MULTIPLY', 
                                  'BINARY_TRUE_DIVIDE', 'BINARY_FLOOR_DIVIDE', 'BINARY_MODULO',
                                  'BINARY_POWER', 'BINARY_AND', 'BINARY_OR', 'BINARY_XOR']:
                if len(stack) >= 2:
                    right_type, right = stack.pop()
                    left_type, left = stack.pop()
                    
                    ops = {
                        'BINARY_ADD': '+', 'BINARY_SUBTRACT': '-', 'BINARY_MULTIPLY': '*',
                        'BINARY_TRUE_DIVIDE': '/', 'BINARY_FLOOR_DIVIDE': '//', 
                        'BINARY_MODULO': '%', 'BINARY_POWER': '**',
                        'BINARY_AND': '&', 'BINARY_OR': '|', 'BINARY_XOR': '^'
                    }
                    op = ops.get(instr.opname, '+')
                    stack.append(('expr', f"({left} {op} {right})"))
                    
            elif instr.opname == 'COMPARE_OP':
                if len(stack) >= 2:
                    right_type, right = stack.pop()
                    left_type, left = stack.pop()
                    stack.append(('expr', f"({left} {instr.argval} {right})"))
                    
            elif instr.opname in ['POP_JUMP_IF_FALSE', 'POP_JUMP_IF_TRUE']:
                if stack:
                    cond_type, condition = stack.pop()
                    if instr.opname == 'POP_JUMP_IF_FALSE':
                        body.append(f"if not ({condition}):")
                    else:
                        body.append(f"if {condition}:")
                    body.append("    # Conditional block")
                    
            elif instr.opname == 'CALL_FUNCTION':
                argc = instr.argval if instr.argval else 0
                args = []
                for _ in range(argc):
                    if stack:
                        arg_type, arg = stack.pop()
                        args.insert(0, str(arg))
                
                if stack:
                    func_type, func = stack.pop()
                    call_expr = f"{func}({', '.join(args)})"
                    stack.append(('call', call_expr))
                    
            elif instr.opname == 'RETURN_VALUE':
                if stack:
                    ret_type, ret_val = stack.pop()
                    body.append(f"return {ret_val}")
                else:
                    body.append("return None")
                    
            elif instr.opname in ['BUILD_LIST', 'BUILD_TUPLE', 'BUILD_SET']:
                count = instr.argval
                items = []
                for _ in range(count):
                    if stack:
                        item_type, item = stack.pop()
                        items.insert(0, str(item))
                
                if instr.opname == 'BUILD_LIST':
                    stack.append(('list', f"[{', '.join(items)}]"))
                elif instr.opname == 'BUILD_TUPLE':
                    stack.append(('tuple', f"({', '.join(items)})"))
                else:
                    stack.append(('set', f"{{{', '.join(items)}}}"))
                    
            elif instr.opname == 'BUILD_MAP':
                count = instr.argval
                items = []
                for _ in range(count):
                    if len(stack) >= 2:
                        val_type, val = stack.pop()
                        key_type, key = stack.pop()
                        items.append(f"{key}: {val}")
                stack.append(('dict', f"{{{', '.join(items)}}}"))
                
            elif instr.opname == 'FOR_ITER':
                if stack:
                    iter_type, iterator = stack[-1]
                    body.append(f"for item in {iterator}:")
                    body.append("    # Loop body")
            
            i += 1
        
        return body
    
    def _translate_instructions(self, code_obj: types.CodeType):
        instructions = list(dis.get_instructions(code_obj))
        
        for const in code_obj.co_consts:
            if isinstance(const, types.CodeType) and const.co_name != '<module>':
                continue
        
        stack = []
        for instr in instructions:
            if instr.opname == 'LOAD_CONST' and not isinstance(instr.argval, types.CodeType):
                stack.append(instr.argval)
            elif instr.opname in ['STORE_NAME', 'STORE_GLOBAL']:
                if stack:
                    value = stack.pop()
                    if isinstance(value, str):
                        self.source_lines.append(f'{instr.argval} = "{value}"')
                    else:
                        self.source_lines.append(f'{instr.argval} = {repr(value)}')
