"""
This file is part of nand2tetris, as taught in The Hebrew University, and
was written by Aviv Yaish. It is an extension to the specifications given
[here](https://www.nand2tetris.org) (Shimon Schocken and Noam Nisan, 2017),
as allowed by the Creative Common Attribution-NonCommercial-ShareAlike 3.0
Unported [License](https://creativecommons.org/licenses/by-nc-sa/3.0/).
"""
import typing


class CompilationEngine:
    """Gets input from a JackTokenizer and emits its parsed structure into an
    output stream.
    """

    def __init__(self, JackTokenizer, output_stream) -> None:
        """
        Creates a new compilation engine with the given input and output. The
        next routine called must be compileClass()
        :param input_stream: The input stream.
        :param output_stream: The output stream.
        """
        # Your code goes here!
        # Note that you can write to output_stream like so:
        self.tokenizer = JackTokenizer
        self.output_stream = output_stream
        self.indentation = 1


    def writer(self, string: str) -> None:
        self.output_stream.write("  " * self.indentation)    
        self.output_stream.write(f"{string}")


    def token_writer(self) -> None:    
        self.writer(f"<{self.tokenizer.token_type()}> {self.tokenizer.current_token_getter()} </{self.tokenizer.token_type()}>\n")


    def general_compile(self, type: str, ending: str, print_end: bool) -> None:
        """Compiles a general line token."""
        # self.writer("<{}>\n".format(type))
        self.indentation += 1
        while self.tokenizer.current_token_getter() != ending:
            self.token_writer()
            self.tokenizer.advance()
        if print_end:
            self.token_writer()
        self.indentation -= 1
        # self.writer("</{}>\n".format(type))


    def compile_class(self) -> None:
        """Compiles a complete class."""
        # self.indentation += 1
        # write class
        self.token_writer()
        self.tokenizer.advance()
        # write class name
        self.token_writer()
        self.tokenizer.advance()
        # write {
        self.token_writer()
        self.tokenizer.advance()
        # compile class var dec
        while self.tokenizer.current_token_getter() != "}":
            if self.tokenizer.current_token_getter() in ["field", "static"]:
                self.compile_class_var_dec()
                self.tokenizer.advance()
            if self.tokenizer.current_token_getter() in ["constructor", "function", "method"]:
                self.compile_subroutine()
                self.tokenizer.advance()
        # write }
        self.token_writer()
        self.indentation -= 1

    def compile_class_var_dec(self) -> None:
        """Compiles a static declaration or a field declaration."""
        self.writer("<classVarDec>\n")
        self.general_compile("classVarDec", ";", True)
        self.writer("</classVarDec>\n")


    def compile_subroutine(self) -> None:
        """
        Compiles a complete method, function, or constructor.
        You can assume that classes with constructors have at least one field,
        you will understand why this is necessary in project 11.
        """
        self.writer("<subroutineDec>\n")
        self.general_compile("subroutineDec", "(", False)
        self.indentation += 1
        self.compile_parameter_list()
        self.writer("<subroutineBody>\n")
        self.indentation += 1
        self.token_writer()
        self.tokenizer.advance()
        while self.tokenizer.current_token_getter() != "}":
            if self.tokenizer.current_token_getter() == "var":
                self.writer("<varDec>\n")
                self.compile_var_dec()
                self.tokenizer.advance()
                self.writer("</varDec>\n")
            else:
                self.compile_statements()
        self.token_writer()
        self.indentation -= 1
        self.writer("</subroutineBody>\n")
        self.indentation -= 1
        self.writer("</subroutineDec>\n")

    def compile_parameter_list(self) -> None:
        """Compiles a (possibly empty) parameter list, not including the 
        enclosing "()".
        """
        self.token_writer()
        self.tokenizer.advance()
        self.writer("<parameterList>\n")
        self.general_compile("parameterList", ")", False)
        self.writer("</parameterList>\n")
        self.token_writer()
        self.tokenizer.advance()

    def compile_var_dec(self) -> None:
        """Compiles a var declaration."""
        self.general_compile("varDec", ";", True)


    def compile_statements(self) -> None:
        """Compiles a sequence of statements, not including the enclosing 
        "{}".
        """
        self.writer("<statements>\n")
        self.indentation += 1
        
        advance = False

        while self.tokenizer.current_token_getter() != "}":
            if advance:
                self.tokenizer.advance()
            advance = True
            if self.tokenizer.current_token_getter() == "let":
                self.compile_let()
            elif self.tokenizer.current_token_getter() == "if":
                self.compile_if()
                advance = False
            elif self.tokenizer.current_token_getter() == "while":
                self.compile_while()
                self.tokenizer.advance()
                advance = False
            elif self.tokenizer.current_token_getter() == "do":
                self.compile_do()
            elif self.tokenizer.current_token_getter() == "return":
                self.compile_return()
        self.indentation -= 1
        self.writer("</statements>\n")
        

    def compile_do(self) -> None:
        """Compiles a do statement."""
        self.writer("<doStatement>\n")
        self.indentation += 1
        self.token_writer()
        self.tokenizer.advance()
        self.compile_subroutine_call()
        self.tokenizer.advance()
        self.token_writer()
        self.indentation -= 1
        self.writer("</doStatement>\n")

    def compile_return(self) -> None:
        """Compiles a return statement."""
        self.writer("<returnStatement>\n")
        self.indentation += 1
        self.token_writer()
        self.tokenizer.advance()
        if self.tokenizer.current_token_getter() != ";":
            self.compile_expression()
        self.token_writer()
        self.indentation -= 1
        self.writer("</returnStatement>\n")

    def compile_let(self) -> None:
        """Compiles a let statement."""
        self.writer("<letStatement>\n")
        self.indentation += 1
        self.token_writer()
        self.tokenizer.advance()
        self.writer("<identifier> {} </identifier>\n".format(self.tokenizer.current_token_getter()))
        self.tokenizer.advance()
        if self.tokenizer.current_token_getter() == "[":
            self.token_writer()
            self.tokenizer.advance()
            self.compile_expression()
            self.token_writer()
            self.tokenizer.advance()
        self.token_writer()
        self.tokenizer.advance()
        self.compile_expression()
        self.token_writer()
        self.indentation -= 1
        self.writer("</letStatement>\n")

    def compile_while(self) -> None:
        """Compiles a while statement."""
        self.writer("<whileStatement>\n")
        self.indentation += 1
        # write while
        self.token_writer()
        self.tokenizer.advance()
        # write (
        self.token_writer()
        self.tokenizer.advance()
        # compile expression
        self.compile_expression()
        # write )
        self.token_writer()
        self.tokenizer.advance()
        # write {
        self.token_writer()
        self.tokenizer.advance()
        #  compile statements
        self.compile_statements()
        self.token_writer()
        self.indentation -= 1
        self.writer("</whileStatement>\n")

    def compile_if(self) -> None:
        """Compiles a if statement, possibly with a trailing else clause."""
        self.writer("<ifStatement>\n")
        self.indentation += 1
        # write if
        self.token_writer()
        self.tokenizer.advance()
        # write (
        self.token_writer()
        self.tokenizer.advance()
        # compile expression
        self.compile_expression()
        # write )
        self.token_writer()
        self.tokenizer.advance()
        # write {
        self.token_writer()
        self.tokenizer.advance()
        #  compile statements
        self.compile_statements()
        self.token_writer()
        if self.tokenizer.has_more_tokens():
            self.tokenizer.advance()
            if self.tokenizer.current_token_getter() == "else":
                self.token_writer()
                self.tokenizer.advance()
                self.token_writer()
                self.tokenizer.advance()
                self.compile_statements()
                self.token_writer()
                self.tokenizer.advance()
        self.indentation -= 1
        self.writer("</ifStatement>\n")

    def compile_expression(self) -> None:
        """Compiles an expression."""
        self.writer("<expression>\n")
        self.indentation += 1
        token_is_operator = False
        while (self.tokenizer.current_token_getter() not in ["]",")", ";", ","]) :
            if token_is_operator:
                self.token_writer()
                token_is_operator = False
                self.tokenizer.advance()
            else:
                self.compile_term()
                token_is_operator = True
        
        self.indentation -= 1
        self.writer("</expression>\n")

    def compile_term(self) -> None:
        """Compiles a term. 
        This routine is faced with a slight difficulty when
        trying to decide between some of the alternative parsing rules.
        Specifically, if the current token is an identifier, the routing must
        distinguish between a variable, an array entry, and a subroutine call.
        A single look-ahead token, which may be one of "[", "(", or "." suffices
        to distinguish between the three possibilities. Any other token is not
        part of this term and should not be advanced over.
        """
        self.writer("<term>\n")
        self.indentation += 1

        # unary operator
        unary = 0
        while self.tokenizer.current_token_getter() in ["-", "~", "^", "#"]:
            self.token_writer()
            self.tokenizer.advance()
            self.writer("<term>\n")
            unary += 1

        # expression
        if self.tokenizer.current_token_getter() == "(":
            self.token_writer()
            self.tokenizer.advance()
            self.compile_expression()
            self.token_writer()
            self.tokenizer.advance()
        else:
            first_term_token = self.tokenizer.current_token_getter()
            first_term_token_type = self.tokenizer.token_type()
            self.tokenizer.advance()
            if self.tokenizer.current_token_getter() == "[":
                self.writer("<{}> {} </{}>\n".format(first_term_token_type, first_term_token, first_term_token_type))
                self.token_writer()
                self.tokenizer.advance()
                self.compile_expression()
                self.token_writer()
                self.tokenizer.advance()
            # subroutine call
            elif self.tokenizer.current_token_getter() in ["(", "."]:
                self.compile_subroutine_call(first_term_token)
                self.tokenizer.advance()     
            else:
                self.writer("<{}> {} </{}>\n".format(first_term_token_type, first_term_token, first_term_token_type))
        for _ in range(unary):
            self.indentation -= 1
            self.writer("</term>\n")
        self.indentation -= 1
        self.writer("</term>\n")
        
    def compile_expression_list(self) -> None:
        """Compiles a (possibly empty) comma-separated list of expressions."""
        self.token_writer()
        self.tokenizer.advance()
        self.writer("<expressionList>\n")
        self.indentation += 1

        while self.tokenizer.current_token_getter() != ")":
            self.compile_expression()
            if self.tokenizer.current_token_getter() == ",":
                self.token_writer()
                self.tokenizer.advance()
        self.indentation -= 1
        self.writer("</expressionList>\n")
        self.token_writer()

    def compile_subroutine_call(self, new_name = False) -> None:
        """Compiles a subroutine call."""
        self.indentation += 1
        if new_name:
            self.writer("<identifier> {} </identifier>\n".format(new_name))
        self.general_compile("subroutineCall", "(", False)
        self.compile_expression_list()
        self.indentation -= 1

        