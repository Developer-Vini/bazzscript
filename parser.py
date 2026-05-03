from lexer import TokenType                 # Import token types from lexer
from interpreter import ASTNode             # Import AST node structure

class Parser:                               # Parser class (builds AST from tokens)
    def __init__(self, lexer):
        self.lexer = lexer                  # Store lexer instance
        self.current_token = self.lexer.get_next_token()  # Get first token
    
    def eat(self, token_type):
        # Consume current token if it matches expected type
        if self.current_token.type == token_type:
            self.current_token = self.lexer.get_next_token()  # Move to next token
        else:
            # Raise error if unexpected token
            raise SyntaxError(f"Token inesperado: esperado {token_type}, encontrado {self.current_token.type} na linha {self.current_token.line}")
    
    def program(self):
        """program : statement_list"""      # Grammar rule
        nodes = self.statement_list()       # Parse list of statements
        return ASTNode('program', children=nodes)  # Return root node
    
    def statement_list(self):
        """statement_list : statement (statement)*"""
        statements = []                     # List of statements
        
        # Continue until EOF or closing brace
        while self.current_token.type != TokenType.EOF and self.current_token.type != TokenType.RBRACE:
            statements.append(self.statement())  # Parse statement
        
        return statements
    
    def statement(self):
        """statement : var_decl | assignment | if_statement | while_statement | print_statement | expression_statement"""
        
        # Decide which type of statement to parse
        if self.current_token.type == TokenType.VAR:
            return self.var_decl()
        elif self.current_token.type == TokenType.IF:
            return self.if_statement()
        elif self.current_token.type == TokenType.WHILE:
            return self.while_statement()
        elif self.current_token.type == TokenType.PRINT:
            return self.print_statement()
        elif self.current_token.type == TokenType.LBRACE:
            return self.block()
        else:
            return self.assignment_or_expression()
    
    def block(self):
        """block : '{' statement_list '}'"""
        self.eat(TokenType.LBRACE)          # Consume '{'
        statements = self.statement_list()  # Parse inner statements
        self.eat(TokenType.RBRACE)          # Consume '}'
        return ASTNode('block', children=statements)  # Return block node
    
    def var_decl(self):
        """var_decl : 'var' IDENTIFIER ('=' expression)? ';'"""
        self.eat(TokenType.VAR)             # Consume 'var'
        var_name = self.current_token.value # Get variable name
        self.eat(TokenType.IDENTIFIER)      # Consume identifier
        
        if self.current_token.type == TokenType.ASSIGN:
            self.eat(TokenType.ASSIGN)      # Consume '='
            expr = self.expression()        # Parse assigned expression
        else:
            expr = ASTNode('number', value=0)  # Default value = 0
        
        if self.current_token.type == TokenType.SEMICOLON:
            self.eat(TokenType.SEMICOLON)   # Optional ';'
        
        return ASTNode('var_decl', value=var_name, children=[expr])  # Return node
    
    def assignment_or_expression(self):
        """assignment_or_expression : IDENTIFIER '=' expression ';' | expression ';'"""
        
        if self.current_token.type == TokenType.IDENTIFIER:
            # Could be assignment or expression
            name = self.current_token.value
            self.eat(TokenType.IDENTIFIER)
            
            if self.current_token.type == TokenType.ASSIGN:
                self.eat(TokenType.ASSIGN)  # Assignment case
                expr = self.expression()
                
                if self.current_token.type == TokenType.SEMICOLON:
                    self.eat(TokenType.SEMICOLON)
                
                return ASTNode('assign', value=name, children=[expr])
            else:
                # Expression starting with variable
                node = ASTNode('variable', value=name)
                left = self.finish_expression(node)
                
                if self.current_token.type == TokenType.SEMICOLON:
                    self.eat(TokenType.SEMICOLON)
                
                return left
        else:
            # Pure expression
            expr = self.expression()
            
            if self.current_token.type == TokenType.SEMICOLON:
                self.eat(TokenType.SEMICOLON)
            
            return expr
    
    def finish_expression(self, left):
        """Continue expression after identifier"""
        
        # Check if next token is an operator
        if self.current_token.type in (TokenType.PLUS, TokenType.MINUS, TokenType.MULTIPLY, TokenType.DIVIDE):
            op = self.current_token
            self.eat(self.current_token.type)
            right = self.expression()
            return ASTNode('binop', value=op.type, children=[left, right])
        
        return left
    
    def if_statement(self):
        """if_statement : 'if' '(' expression ')' statement ('else' statement)?"""
        
        self.eat(TokenType.IF)              # Consume 'if'
        self.eat(TokenType.LPAREN)          # Consume '('
        condition = self.expression()       # Parse condition
        self.eat(TokenType.RPAREN)          # Consume ')'
        
        then_block = self.statement()       # Parse "then" block
        
        if self.current_token.type == TokenType.ELSE:
            self.eat(TokenType.ELSE)        # Consume 'else'
            else_block = self.statement()   # Parse "else" block
            return ASTNode('if', children=[condition, then_block, else_block])
        
        return ASTNode('if', children=[condition, then_block])
    
    def while_statement(self):
        """while_statement : 'while' '(' expression ')' statement"""
        
        self.eat(TokenType.WHILE)           # Consume 'while'
        self.eat(TokenType.LPAREN)          # Consume '('
        condition = self.expression()       # Parse condition
        self.eat(TokenType.RPAREN)          # Consume ')'
        
        body = self.statement()             # Parse loop body
        
        return ASTNode('while', children=[condition, body])
    
    def print_statement(self):
        """print_statement : 'print' expression ';'"""
        
        self.eat(TokenType.PRINT)           # Consume 'print'
        expr = self.expression()            # Parse expression
        
        if self.current_token.type == TokenType.SEMICOLON:
            self.eat(TokenType.SEMICOLON)   # Optional ';'
        
        return ASTNode('print', children=[expr])
    
    def expression(self):
        """expression : comparison (('==' | '!=') comparison)*"""
        
        node = self.comparison()            # Start with comparison
        
        # Handle == and !=
        while self.current_token.type in (TokenType.EQUALS, TokenType.NOT_EQUALS):
            op = self.current_token
            self.eat(self.current_token.type)
            node = ASTNode('binop', value=op.type, children=[node, self.comparison()])
        
        return node
    
    def comparison(self):
        """comparison : term (('<' | '>' | '<=' | '>=') term)*"""
        
        node = self.term()
        
        # Handle comparison operators
        while self.current_token.type in (TokenType.LESS, TokenType.GREATER, 
                                         TokenType.LESS_EQUAL, TokenType.GREATER_EQUAL):
            op = self.current_token
            self.eat(self.current_token.type)
            node = ASTNode('binop', value=op.type, children=[node, self.term()])
        
        return node
    
    def term(self):
        """term : factor (('+' | '-') factor)*"""
        
        node = self.factor()
        
        # Handle + and -
        while self.current_token.type in (TokenType.PLUS, TokenType.MINUS):
            op = self.current_token
            self.eat(self.current_token.type)
            node = ASTNode('binop', value=op.type, children=[node, self.factor()])
        
        return node
    
    def factor(self):
        """factor : primary (('*' | '/') primary)*"""
        
        node = self.primary()
        
        # Handle * and /
        while self.current_token.type in (TokenType.MULTIPLY, TokenType.DIVIDE):
            op = self.current_token
            self.eat(self.current_token.type)
            node = ASTNode('binop', value=op.type, children=[node, self.primary()])
        
        return node
    
    def primary(self):
        """primary : NUMBER | STRING | IDENTIFIER | '(' expression ')'"""
        
        token = self.current_token
        
        if token.type == TokenType.NUMBER:
            self.eat(TokenType.NUMBER)      # Consume number
            return ASTNode('number', value=token.value)
        
        elif token.type == TokenType.STRING:
            self.eat(TokenType.STRING)      # Consume string
            return ASTNode('string', value=token.value)
        
        elif token.type == TokenType.IDENTIFIER:
            name = token.value
            self.eat(TokenType.IDENTIFIER)  # Consume identifier
            return ASTNode('variable', value=name)
        
        elif token.type == TokenType.LPAREN:
            self.eat(TokenType.LPAREN)      # Consume '('
            node = self.expression()        # Parse inner expression
            self.eat(TokenType.RPAREN)      # Consume ')'
            return node
        
        # Error if none match
        raise SyntaxError(f"Token inesperado: {token.type} na linha {token.line}")
    
    def parse(self):
        """Main parsing method"""
        return self.program()               # Start parsing from program rule