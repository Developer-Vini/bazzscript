from enum import Enum                          # Import Enum to define node types
from dataclasses import dataclass, field       # Import dataclass utilities (not heavily used here)
from typing import Any, Dict, List             # Import typing helpers

class NodeType(Enum):                          # Enum representing AST node types
    PROGRAM = 'program'                        # Root node (entire program)
    NUMBER = 'number'                          # Numeric literal
    STRING = 'string'                          # String literal
    BINOP = 'binop'                            # Binary operation (e.g., +, -, *)
    VAR_DECL = 'var_decl'                      # Variable declaration
    ASSIGN = 'assign'                          # Variable assignment
    VARIABLE = 'variable'                      # Variable access
    IF = 'if'                                  # If statement
    WHILE = 'while'                            # While loop
    PRINT = 'print'                            # Print statement
    BLOCK = 'block'                            # Code block (scope)

class ASTNode:                                 # Represents a node in the AST
    def __init__(self, node_type: str, value=None, children=None):
        self.type = node_type                  # Node type (string or enum)
        self.value = value                     # Value stored in node (if any)
        self.children = children if children else []  # Child nodes list
    
    def __repr__(self):
        return f"ASTNode({self.type}, {self.value}, {len(self.children)} children)"  # Debug representation

class Environment:                             # Represents variable scope
    def __init__(self, parent=None):
        self.variables: Dict[str, Any] = {}    # Dictionary storing variables
        self.parent = parent                  # Reference to parent scope
    
    def get(self, name: str) -> Any:          # Retrieve variable value
        if name in self.variables:
            return self.variables[name]        # Return if found in current scope
        elif self.parent:
            return self.parent.get(name)       # Otherwise check parent scope
        else:
            raise NameError(f"Variável '{name}' não definida")  # Error if not found
    
    def set(self, name: str, value: Any):     # Create variable in current scope
        self.variables[name] = value
    
    def update(self, name: str, value: Any):  # Update existing variable
        if name in self.variables:
            self.variables[name] = value      # Update in current scope
        elif self.parent:
            self.parent.update(name, value)   # Update in parent scope
        else:
            raise NameError(f"Variável '{name}' não definida")  # Error if not found

class Interpreter:                            # Main interpreter class
    def __init__(self):
        self.global_env = Environment()       # Global scope
        self.current_env = self.global_env    # Current scope pointer
    
    def interpret(self, node: ASTNode) -> Any:  # Dispatch method
        method_name = f'visit_{node.type}'     # Build method name dynamically
        visitor = getattr(self, method_name, self.generic_visit)  # Get method or fallback
        return visitor(node)                   # Call visitor method
    
    def generic_visit(self, node: ASTNode):
        raise Exception(f'Nenhum método visit_{node.type} encontrado')  # Error if no handler
    
    def visit_program(self, node: ASTNode) -> Any:
        result = None                          # Store last result
        for child in node.children:            # Execute each statement
            result = self.interpret(child)
        return result                          # Return last evaluated result
    
    def visit_block(self, node: ASTNode) -> Any:
        # Create new scope
        previous_env = self.current_env        # Save current environment
        self.current_env = Environment(previous_env)  # Create new child scope
        
        result = None
        try:
            for child in node.children:        # Execute block statements
                result = self.interpret(child)
        finally:
            self.current_env = previous_env    # Restore previous scope
        
        return result
    
    def visit_var_decl(self, node: ASTNode) -> Any:
        var_name = node.value                  # Variable name
        value = self.interpret(node.children[0]) if node.children else 0  # Evaluate value or default 0
        self.current_env.set(var_name, value)  # Store variable
        return value                           # Return assigned value
    
    def visit_assign(self, node: ASTNode) -> Any:
        var_name = node.value                  # Variable name
        value = self.interpret(node.children[0])  # Evaluate right side
        
        # Check if variable exists
        try:
            self.current_env.get(var_name)     # Try to access it
            self.current_env.update(var_name, value)  # Update if exists
        except NameError:
            # If not exists, create it in current scope
            self.current_env.set(var_name, value)
        
        return value
    
    def visit_variable(self, node: ASTNode) -> Any:
        return self.current_env.get(node.value)  # Return variable value
    
    def visit_number(self, node: ASTNode) -> Any:
        return node.value                        # Return number directly
    
    def visit_string(self, node: ASTNode) -> Any:
        return node.value                        # Return string directly
    
    def visit_binop(self, node: ASTNode) -> Any:
        from lexer import TokenType              # Import token types for operators
        
        left = self.interpret(node.children[0])  # Evaluate left operand
        right = self.interpret(node.children[1]) # Evaluate right operand
        
        op = node.value                          # Operator type
        
        if op == TokenType.PLUS:
            return left + right                  # Addition
        elif op == TokenType.MINUS:
            return left - right                  # Subtraction
        elif op == TokenType.MULTIPLY:
            return left * right                  # Multiplication
        elif op == TokenType.DIVIDE:
            if right == 0:
                raise ZeroDivisionError("Divisão por zero")  # Prevent division by zero
            return left / right
        elif op == TokenType.EQUALS:
            return left == right                 # Equality comparison
        elif op == TokenType.NOT_EQUALS:
            return left != right                 # Inequality comparison
        elif op == TokenType.LESS:
            return left < right                  # Less than
        elif op == TokenType.GREATER:
            return left > right                  # Greater than
        elif op == TokenType.LESS_EQUAL:
            return left <= right                 # Less or equal
        elif op == TokenType.GREATER_EQUAL:
            return left >= right                 # Greater or equal
        else:
            raise Exception(f"Operador binário desconhecido: {op}")  # Unknown operator
    
    def visit_if(self, node: ASTNode) -> Any:
        condition = self.interpret(node.children[0])  # Evaluate condition
        
        if condition:
            return self.interpret(node.children[1])   # Execute "then" block
        elif len(node.children) > 2:
            return self.interpret(node.children[2])   # Execute "else" block
        
        return None
    
    def visit_while(self, node: ASTNode) -> Any:
        result = None
        max_iterations = 1000                         # Protection against infinite loops
        iterations = 0
        
        while self.interpret(node.children[0]) and iterations < max_iterations:
            result = self.interpret(node.children[1]) # Execute loop body
            iterations += 1
        
        if iterations >= max_iterations:
            raise RuntimeError("Loop infinito detectado")  # Stop infinite loop
        
        return result
    
    def visit_print(self, node: ASTNode) -> Any:
        value = self.interpret(node.children[0])      # Evaluate expression
        print(value)                                  # Print result
        return value                                  # Return printed value