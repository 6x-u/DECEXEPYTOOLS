import dis
import types
from typing import List, Dict, Any

class OpcodeTranslator:
    def __init__(self):
        self.opcode_handlers = self._initialize_handlers()
        self.stack = []
        self.variables = {}
        self.source_lines = []
        
    def _initialize_handlers(self):
        return {
            'LOAD_CONST': self._handle_load_const,
            'LOAD_FAST': self._handle_load_fast,
            'LOAD_GLOBAL': self._handle_load_global,
            'LOAD_NAME': self._handle_load_name,
            'STORE_FAST': self._handle_store_fast,
            'STORE_GLOBAL': self._handle_store_global,
            'STORE_NAME': self._handle_store_name,
            'BINARY_ADD': self._handle_binary_add,
            'BINARY_SUBTRACT': self._handle_binary_subtract,
            'BINARY_MULTIPLY': self._handle_binary_multiply,
            'BINARY_TRUE_DIVIDE': self._handle_binary_divide,
            'BINARY_POWER': self._handle_binary_power,
            'COMPARE_OP': self._handle_compare_op,
            'POP_JUMP_IF_FALSE': self._handle_pop_jump_if_false,
            'POP_JUMP_IF_TRUE': self._handle_pop_jump_if_true,
            'JUMP_FORWARD': self._handle_jump_forward,
            'JUMP_ABSOLUTE': self._handle_jump_absolute,
            'CALL_FUNCTION': self._handle_call_function,
            'RETURN_VALUE': self._handle_return_value,
            'BUILD_LIST': self._handle_build_list,
            'BUILD_TUPLE': self._handle_build_tuple,
            'BUILD_MAP': self._handle_build_map,
            'BUILD_SET': self._handle_build_set,
            'UNPACK_SEQUENCE': self._handle_unpack_sequence,
            'GET_ITER': self._handle_get_iter,
            'FOR_ITER': self._handle_for_iter,
        }
    
    def translate_bytecode_to_python(self, code_obj: types.CodeType) -> str:
        self.stack = []
        self.variables = {}
        self.source_lines = []
        
        instructions = list(dis.get_instructions(code_obj))
        
        for instr in instructions:
            handler = self.opcode_handlers.get(instr.opname)
            if handler:
                handler(instr, code_obj)
        
        return '\n'.join(self.source_lines)
    
    def _handle_load_const(self, instr, code_obj):
        self.stack.append(repr(instr.argval))
    
    def _handle_load_fast(self, instr, code_obj):
        self.stack.append(instr.argval)
    
    def _handle_load_global(self, instr, code_obj):
        self.stack.append(instr.argval)
    
    def _handle_load_name(self, instr, code_obj):
        self.stack.append(instr.argval)
    
    def _handle_store_fast(self, instr, code_obj):
        if self.stack:
            value = self.stack.pop()
            var_name = instr.argval
            self.variables[var_name] = value
            self.source_lines.append(f"{var_name} = {value}")
    
    def _handle_store_global(self, instr, code_obj):
        if self.stack:
            value = self.stack.pop()
            var_name = instr.argval
            self.source_lines.append(f"global {var_name}")
            self.source_lines.append(f"{var_name} = {value}")
    
    def _handle_store_name(self, instr, code_obj):
        if self.stack:
            value = self.stack.pop()
            var_name = instr.argval
            self.source_lines.append(f"{var_name} = {value}")
    
    def _handle_binary_add(self, instr, code_obj):
        if len(self.stack) >= 2:
            right = self.stack.pop()
            left = self.stack.pop()
            self.stack.append(f"({left} + {right})")
    
    def _handle_binary_subtract(self, instr, code_obj):
        if len(self.stack) >= 2:
            right = self.stack.pop()
            left = self.stack.pop()
            self.stack.append(f"({left} - {right})")
    
    def _handle_binary_multiply(self, instr, code_obj):
        if len(self.stack) >= 2:
            right = self.stack.pop()
            left = self.stack.pop()
            self.stack.append(f"({left} * {right})")
    
    def _handle_binary_divide(self, instr, code_obj):
        if len(self.stack) >= 2:
            right = self.stack.pop()
            left = self.stack.pop()
            self.stack.append(f"({left} / {right})")
    
    def _handle_binary_power(self, instr, code_obj):
        if len(self.stack) >= 2:
            right = self.stack.pop()
            left = self.stack.pop()
            self.stack.append(f"({left} ** {right})")
    
    def _handle_compare_op(self, instr, code_obj):
        if len(self.stack) >= 2:
            right = self.stack.pop()
            left = self.stack.pop()
            op = instr.argval
            self.stack.append(f"({left} {op} {right})")
    
    def _handle_pop_jump_if_false(self, instr, code_obj):
        if self.stack:
            condition = self.stack.pop()
            self.source_lines.append(f"if not {condition}:")
            self.source_lines.append("    # Code block here")
    
    def _handle_pop_jump_if_true(self, instr, code_obj):
        if self.stack:
            condition = self.stack.pop()
            self.source_lines.append(f"if {condition}:")
            self.source_lines.append("    # Code block here")
    
    def _handle_jump_forward(self, instr, code_obj):
        pass
    
    def _handle_jump_absolute(self, instr, code_obj):
        pass
    
    def _handle_call_function(self, instr, code_obj):
        argc = instr.argval if instr.argval else 0
        args = []
        for _ in range(argc):
            if self.stack:
                args.insert(0, self.stack.pop())
        
        if self.stack:
            func = self.stack.pop()
            call_expr = f"{func}({', '.join(args)})"
            self.stack.append(call_expr)
    
    def _handle_return_value(self, instr, code_obj):
        if self.stack:
            value = self.stack.pop()
            self.source_lines.append(f"return {value}")
    
    def _handle_build_list(self, instr, code_obj):
        count = instr.argval
        items = []
        for _ in range(count):
            if self.stack:
                items.insert(0, self.stack.pop())
        self.stack.append(f"[{', '.join(items)}]")
    
    def _handle_build_tuple(self, instr, code_obj):
        count = instr.argval
        items = []
        for _ in range(count):
            if self.stack:
                items.insert(0, self.stack.pop())
        self.stack.append(f"({', '.join(items)})")
    
    def _handle_build_map(self, instr, code_obj):
        count = instr.argval
        items = []
        for _ in range(count):
            if len(self.stack) >= 2:
                value = self.stack.pop()
                key = self.stack.pop()
                items.append(f"{key}: {value}")
        self.stack.append(f"{{{', '.join(items)}}}")
    
    def _handle_build_set(self, instr, code_obj):
        count = instr.argval
        items = []
        for _ in range(count):
            if self.stack:
                items.insert(0, self.stack.pop())
        self.stack.append(f"{{{', '.join(items)}}}")
    
    def _handle_unpack_sequence(self, instr, code_obj):
        count = instr.argval
        if self.stack:
            sequence = self.stack.pop()
            for i in range(count):
                self.stack.append(f"{sequence}[{i}]")
    
    def _handle_get_iter(self, instr, code_obj):
        if self.stack:
            iterable = self.stack.pop()
            self.stack.append(f"iter({iterable})")
    
    def _handle_for_iter(self, instr, code_obj):
        if self.stack:
            iterator = self.stack[-1]
            self.source_lines.append(f"for item in {iterator}:")
            self.source_lines.append("    # Loop body here")
