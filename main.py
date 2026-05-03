import sys                                   # Import sys to access command-line arguments and exit
from lexer import Lexer                      # Import the Lexer (lexical analyzer)
from parser import Parser                    # Import the Parser (syntax analyzer)
from interpreter import Interpreter          # Import the Interpreter (executes AST)

class ProgrammingLanguage:                   # Main class that ties everything together
    def __init__(self):
        self.interpreter = Interpreter()     # Create an interpreter instance
    
    def run_file(self, filename):
        """Execute a .baz file"""           # Method to run a file
        try:
            with open(filename, 'r', encoding='utf-8') as file:  # Open file in read mode
                source = file.read()         # Read entire file content
            self.execute(source, filename)   # Execute the code
        except FileNotFoundError:
            print(f"Erro: Arquivo '{filename}' não encontrado")  # File not found error
            sys.exit(1)                      # Exit program with error code
    
    def run_prompt(self):
        """Interactive REPL mode"""          # Read-Eval-Print Loop
        print("Linguagem de Programação Interativa")  # Intro message
        print("Digite 'sair' para sair")     # Exit instructions
        print("=" * 40)                      # Separator line
        
        while True:                          # Infinite loop for REPL
            try:
                line = input(">>> ")         # Read user input
                if line.lower() in ('sair', 'exit', 'quit'):  # Exit commands
                    break                   # Exit loop
                if line.strip():             # Ignore empty input
                    self.execute(line, "<stdin>")  # Execute input line
            except KeyboardInterrupt:
                print("\nPara sair, digite 'sair'")  # Handle Ctrl+C
            except Exception as e:
                print(f"Erro: {e}")          # Print generic error
    
    def execute(self, source, source_name="<unknown>"):
        """Execute source code"""            # Core execution pipeline
        try:
            # Lexical analysis
            lexer = Lexer(source)            # Convert text into tokens
            
            # Syntax analysis
            parser = Parser(lexer)           # Create parser with lexer
            ast = parser.parse()             # Generate AST (Abstract Syntax Tree)
            
            # Interpretation
            result = self.interpreter.interpret(ast)  # Execute AST
            
        except SyntaxError as e:
            print(f"Erro de sintaxe em '{source_name}': {e}")  # Syntax error
        except NameError as e:
            print(f"Erro de nome em '{source_name}': {e}")     # Undefined variable error
        except Exception as e:
            print(f"Erro em '{source_name}': {e}")             # Generic runtime error

def main():
    lang = ProgrammingLanguage()             # Create language instance
    
    if len(sys.argv) > 1:                    # Check if a file was passed as argument
        # Run file
        lang.run_file(sys.argv[1])           # Execute file from command line
    else:
        # Interactive mode
        try:
            lang.run_prompt()                # Start REPL
        except Exception as e:
            print(f"Erro fatal: {e}")        # Fatal error handling
            sys.exit(1)                      # Exit with error code

if __name__ == "__main__":                  # Entry point check
    main()                                   # Run main function