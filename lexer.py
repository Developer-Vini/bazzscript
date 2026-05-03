from enum import Enum                 # Import Enum to define constant token types
from dataclasses import dataclass     # Import dataclass to simplify class creation

class TokenType(Enum):                # Enum representing all possible token types
    # Keywords
    IF = 'IF'                         # 'if' keyword
    ELSE = 'ELSE'                     # 'else' keyword
    WHILE = 'WHILE'                   # 'while' keyword
    FOR = 'FOR'                       # 'for' keyword
    PRINT = 'PRINT'                   # 'print' keyword
    VAR = 'VAR'                       # 'var' keyword
    FUNC = 'FUNC'                     # 'func' keyword
    RETURN = 'RETURN'                 # 'return' keyword
    
    # Literals
    NUMBER = 'NUMBER'                 # Numeric literal (int or float)
    STRING = 'STRING'                 # String literal
    IDENTIFIER = 'IDENTIFIER'         # Variable/function name
    
    # Operators
    PLUS = 'PLUS'                     # +
    MINUS = 'MINUS'                   # -
    MULTIPLY = 'MULTIPLY'             # *
    DIVIDE = 'DIVIDE'                 # /
    ASSIGN = 'ASSIGN'                 # =
    EQUALS = 'EQUALS'                 # ==
    NOT_EQUALS = 'NOT_EQUALS'         # !=
    LESS = 'LESS'                     # <
    GREATER = 'GREATER'               # >
    LESS_EQUAL = 'LESS_EQUAL'         # <=
    GREATER_EQUAL = 'GREATER_EQUAL'   # >=
    
    # Delimiters
    LPAREN = 'LPAREN'                 # (
    RPAREN = 'RPAREN'                 # )
    LBRACE = 'LBRACE'                 # {
    RBRACE = 'RBRACE'                 # }
    SEMICOLON = 'SEMICOLON'           # ;
    COMMA = 'COMMA'                   # ,
    
    # Special
    EOF = 'EOF'                       # End of file/input

@dataclass
class Token:                          # Represents a token object
    type: TokenType                  # Token type (from TokenType enum)
    value: any                       # Actual value (e.g., number, string)
    line: int                        # Line number in source code
    column: int                      # Column number in source code

class Lexer:                         # Lexer class responsible for tokenizing input
    def __init__(self, source):      # Constructor
        self.source = source         # Store the source code
        self.pos = 0                 # Current position index
        self.line = 1                # Current line number
        self.column = 1              # Current column number
        self.current_char = self.source[0] if source else None  # First character or None
        
    def advance(self):               # Move to the next character
        if self.current_char == '\n':   # If current char is newline
            self.line += 1              # Increment line number
            self.column = 1             # Reset column
        else:
            self.column += 1            # Move column forward
            
        self.pos += 1                  # Move position index forward
        if self.pos < len(self.source):# If still inside source
            self.current_char = self.source[self.pos]  # Update current char
        else:
            self.current_char = None   # End of input
    
    def peek(self):                  # Look at next character without consuming it
        peek_pos = self.pos + 1      # Next position
        if peek_pos < len(self.source):
            return self.source[peek_pos]  # Return next char
        return None                  # Return None if out of bounds
    
    def skip_whitespace(self):       # Skip spaces, tabs, and carriage returns
        while self.current_char and self.current_char in ' \t\r':
            self.advance()           # Keep advancing
    
    def skip_comment(self):          # Skip comments starting with '#'
        while self.current_char and self.current_char != '\n':
            self.advance()           # Skip until newline
    
    def read_number(self):           # Read a number (int or float)
        result = ''                  # Accumulate digits
        while self.current_char and (self.current_char.isdigit() or self.current_char == '.'):
            result += self.current_char   # Append digit or dot
            self.advance()                # Move forward
        
        if '.' in result:            # If it contains a dot
            return float(result)     # Return float
        return int(result)           # Otherwise return integer
    
    def read_string(self):           # Read a string literal
        self.advance()               # Skip opening quote
        result = ''                  # Accumulate characters
        while self.current_char and self.current_char != '"':
            result += self.current_char   # Append character
            self.advance()                # Move forward
        
        if self.current_char == '"': # If closing quote found
            self.advance()           # Skip closing quote
            
        return result               # Return string content
    
    def read_identifier(self):       # Read identifiers and keywords
        result = ''                  # Accumulate characters
        while self.current_char and (self.current_char.isalnum() or self.current_char == '_'):
            result += self.current_char   # Append valid identifier char
            self.advance()                # Move forward
        
        # Check if it's a keyword
        keywords = {
            'if': TokenType.IF,
            'else': TokenType.ELSE,
            'while': TokenType.WHILE,
            'for': TokenType.FOR,
            'print': TokenType.PRINT,
            'var': TokenType.VAR,
            'func': TokenType.FUNC,
            'return': TokenType.RETURN
        }
        
        return keywords.get(result, TokenType.IDENTIFIER), result  # Return type and value
    
    def get_next_token(self):        # Main method to get next token
        while self.current_char:     # Loop until end of input
            # Skip whitespace
            if self.current_char in ' \t\r':
                self.skip_whitespace()
                continue
            
            # Skip comments
            if self.current_char == '#':
                self.skip_comment()
                continue
            
            # Newline
            if self.current_char == '\n':
                self.advance()
                continue
            
            # Numbers
            if self.current_char.isdigit():
                return Token(TokenType.NUMBER, self.read_number(), self.line, self.column)
            
            # Strings
            if self.current_char == '"':
                return Token(TokenType.STRING, self.read_string(), self.line, self.column)
            
            # Identifiers and keywords
            if self.current_char.isalpha() or self.current_char == '_':
                token_type, value = self.read_identifier()
                return Token(token_type, value, self.line, self.column)
            
            # Operators and delimiters
            char = self.current_char   # Store current char
            
            if char == '+':
                self.advance()
                return Token(TokenType.PLUS, '+', self.line, self.column)
            elif char == '-':
                self.advance()
                return Token(TokenType.MINUS, '-', self.line, self.column)
            elif char == '*':
                self.advance()
                return Token(TokenType.MULTIPLY, '*', self.line, self.column)
            elif char == '/':
                self.advance()
                return Token(TokenType.DIVIDE, '/', self.line, self.column)
            elif char == '=':
                self.advance()
                if self.current_char == '=':
                    self.advance()
                    return Token(TokenType.EQUALS, '==', self.line, self.column)
                return Token(TokenType.ASSIGN, '=', self.line, self.column)
            elif char == '!':
                self.advance()
                if self.current_char == '=':
                    self.advance()
                    return Token(TokenType.NOT_EQUALS, '!=', self.line, self.column)
            elif char == '<':
                self.advance()
                if self.current_char == '=':
                    self.advance()
                    return Token(TokenType.LESS_EQUAL, '<=', self.line, self.column)
                return Token(TokenType.LESS, '<', self.line, self.column)
            elif char == '>':
                self.advance()
                if self.current_char == '=':
                    self.advance()
                    return Token(TokenType.GREATER_EQUAL, '>=', self.line, self.column)
                return Token(TokenType.GREATER, '>', self.line, self.column)
            elif char == '(':
                self.advance()
                return Token(TokenType.LPAREN, '(', self.line, self.column)
            elif char == ')':
                self.advance()
                return Token(TokenType.RPAREN, ')', self.line, self.column)
            elif char == '{':
                self.advance()
                return Token(TokenType.LBRACE, '{', self.line, self.column)
            elif char == '}':
                self.advance()
                return Token(TokenType.RBRACE, '}', self.line, self.column)
            elif char == ';':
                self.advance()
                return Token(TokenType.SEMICOLON, ';', self.line, self.column)
            elif char == ',':
                self.advance()
                return Token(TokenType.COMMA, ',', self.line, self.column)
            
            # If character is not recognized
            raise SyntaxError(f"Invalid character '{char}' at line {self.line}, column {self.column}")
        
        # Return EOF token when input ends
        return Token(TokenType.EOF, None, self.line, self.column)