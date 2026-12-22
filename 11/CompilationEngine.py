"""
This file is part of nand2tetris, as taught in The Hebrew University, and
was written by Aviv Yaish. It is an extension to the specifications given
[here](https://www.nand2tetris.org) (Shimon Schocken and Noam Nisan, 2017),
as allowed by the Creative Common Attribution-NonCommercial-ShareAlike 3.0
Unported [License](https://creativecommons.org/licenses/by-nc-sa/3.0/).
"""
import typing
import copy
from SymbolTable import SymbolTable

class CompilationEngine:
    """Gets input from a JackTokenizer and emits its parsed structure into an
    output stream.
    """

    def __init__(self, JackTokenizer, vm_writer) -> None:
        """
        Creates a new compilation engine with the given input and output. The
        next routine called must be compileClass()
        :param JackTokenizer: the input stream
        :param vm_writer: the output stream
        """
        self.vm_writer = vm_writer
        self.tokenizer = JackTokenizer
        self.lable_count = 0


    def compile_class(self) -> None:
        """Compiles a complete class."""
        # create a dictionary of all the methods of this class
        self.methods = []
        tokenizer_copy = copy.deepcopy(self.tokenizer)
        while tokenizer_copy.has_more_tokens():
            if tokenizer_copy.current_token_getter() == "method":
                tokenizer_copy.advance()
                tokenizer_copy.advance()
                self.methods.append(tokenizer_copy.current_token_getter())
            tokenizer_copy.advance()

        # class name
        self.tokenizer.advance()
        self.class_name = self.tokenizer.current_token_getter()
        self.tokenizer.advance()
        # {
        self.tokenizer.advance()

        self.symbol_table = SymbolTable()
        self.symbol_table.start_subroutine()
        
        # compile class var dec
        while self.tokenizer.current_token_getter() != "}":
            if self.tokenizer.current_token_getter() in ["field", "static"]:
                self.compile_class_var_dec()
                self.tokenizer.advance()
            if self.tokenizer.current_token_getter() in ["constructor", "function", "method"]:
                self.compile_subroutine()
                self.tokenizer.advance()

        # }
        if self.tokenizer.has_more_tokens():
            self.tokenizer.advance()
        # self.tokenizer.advance()

    def compile_class_var_dec(self) -> None:
        """Compiles a static declaration or a field declaration."""

        kind = self.tokenizer.current_token_getter()
        self.tokenizer.advance()
        type = self.tokenizer.current_token_getter()
        self.tokenizer.advance()
        # name = self.tokenizer.current_token_getter()
        # self.tokenizer.advance()
        # self.symbol_table.define(name, type, kind)

        # are there more names to define? 
        while self.tokenizer.current_token_getter() != ";":
            if self.tokenizer.current_token_getter() == ",":
                self.tokenizer.advance()        
            name = self.tokenizer.current_token_getter()
            self.tokenizer.advance()
            self.symbol_table.define(name, type, kind)
            # if it a comma, skip it


    def compile_subroutine(self) -> None:
        """
        Compiles a complete method, function, or constructor.
        You can assume that classes with constructors have at least one field,
        you will understand why this is necessary in project 11.
        """
        self.symbol_table.start_subroutine()
        dec = self.tokenizer.current_token_getter()
        self.tokenizer.advance()
        type = self.tokenizer.current_token_getter()
        self.tokenizer.advance()
        name = self.tokenizer.current_token_getter()
        self.tokenizer.advance()
        # method has this as an argument
        if dec == "method":
            self.symbol_table.define("this", self.class_name, "arg")
        # return type
        self.tokenizer.advance()
        self.compile_parameter_list()
        # )
        self.tokenizer.advance()

        # understand how many variables are there.
        tokenizer_copy = copy.deepcopy(self.tokenizer)
        # {
        tokenizer_copy.advance()
        parenthesis_count = 0
        num_of_vars = 0
        while tokenizer_copy.current_token_getter() != "}" or parenthesis_count != 0:
            # Only leave if the } is of the subroutine
            if tokenizer_copy.current_token_getter() == "{":
                parenthesis_count += 1
            elif tokenizer_copy.current_token_getter() == "}":
                parenthesis_count -= 1
            if tokenizer_copy.current_token_getter() == "var":
                num_of_vars += 1
                while tokenizer_copy.current_token_getter() != ";":
                    if tokenizer_copy.current_token_getter() == ",":
                        num_of_vars += 1
                    tokenizer_copy.advance()
            tokenizer_copy.advance()
        # }
        #Write the funcition 
        self.vm_writer.write_function(self.class_name + "." + name, num_of_vars)
        
        if dec == "method":
            self.vm_writer.write_push("argument", 0)
            self.vm_writer.write_pop("pointer", 0)
        elif dec == "constructor":
            self.vm_writer.write_push("constant", self.symbol_table.var_count("field"))
            self.vm_writer.write_call("Memory.alloc", 1)
            self.vm_writer.write_pop("pointer", 0)
        self.tokenizer.advance()
        while self.tokenizer.current_token_getter() != "}":
            if self.tokenizer.current_token_getter() == "var":
                self.compile_var_dec()
                self.tokenizer.advance()
            else:
                self.compile_statements(single_statement=True, void_usage = (type =="void"))
        
        # if dec == "constructor":
        #     self.vm_writer.write_push("pointer", 0)
        #     self.vm_writer.write_pop("temp", 0)
        #     pass
        # if type == "void":
        #     self.vm_writer.write_push("constant", 0)
        #     self.vm_writer.write_return()
        # }
        # self.tokenizer.advance()

            
        

    def compile_parameter_list(self) -> None:
        """Compiles a (possibly empty) parameter list, not including the 
        enclosing "()".
        """
        # check if the parameter list is empty
        if self.tokenizer.current_token_getter() == ")":
            return

        # parameter list start
        while (self.tokenizer.current_token_getter() != ")"):
            type = self.tokenizer.current_token_getter()
            self.tokenizer.advance()
            name = self.tokenizer.current_token_getter()
            self.tokenizer.advance()
            self.symbol_table.define(name, type, "arg")
            if self.tokenizer.current_token_getter() == ",":
                self.tokenizer.advance()
        
        # )
        # self.tokenizer.advance()

    def compile_var_dec(self) -> None:
        """Compiles a var declaration."""
        # It's the same as compile_class_var_dec
        # So I will just call it.
        self.compile_class_var_dec()


    def compile_statements(self, single_statement = False, void_usage = False) -> None:
        """Compiles a sequence of statements, not including the enclosing 
        "{}".
        """
        
        advance = False
        # if single_statement == True :
        while self.tokenizer.current_token_getter() != "}":
            if advance:
                self.tokenizer.advance()
            advance = True
            if self.tokenizer.current_token_getter() == "let":
                self.compile_let()
            elif self.tokenizer.current_token_getter() == "if":
                self.compile_if()
                # self.tokenizer.advance()
                advance = False
            elif self.tokenizer.current_token_getter() == "while":
                self.compile_while()
                self.tokenizer.advance()
                advance = False
            elif self.tokenizer.current_token_getter() == "do":
                self.compile_do()
            elif self.tokenizer.current_token_getter() == "return":
                self.compile_return(void_usage)
                # self.tokenizer.advance()

            if single_statement:
                if advance:
                    self.tokenizer.advance()
                break
        

    def compile_do(self) -> None:
        """Compiles a do statement."""
        # do
        self.tokenizer.advance()
        self.compile_subroutine_call()
        self.vm_writer.write_pop("temp", 0)
        # ;
        # self.tokenizer.advance()

    def compile_return(self, void_usage = False) -> None:
        """Compiles a return statement."""
        # return
        self.tokenizer.advance()
        # If the return statement is empty, the void function should return 0
        # that is done in the compile_subroutine function.
        if self.tokenizer.current_token_getter() != ";":
            self.compile_expression(term_caller=True)
        
        if void_usage:
            self.vm_writer.write_push("constant", 0)
            # pass
        self.vm_writer.write_return()

    def compile_let(self) -> None:
        """Compiles a let statement."""

        # let
        self.tokenizer.advance()
        name = self.tokenizer.current_token_getter()
        # self.tokenizer.advance()
        
        tokenizer_copy = copy.deepcopy(self.tokenizer)
        tokenizer_copy.advance()

        if tokenizer_copy.current_token_getter() == "[":
            # self.tokenizer.advance()
            self.compile_expression()
        # =
        else:
            self.tokenizer.advance()
            self.tokenizer.advance()
            self.compile_expression(term_caller=True)
            self.vm_writer.write_pop(self.symbol_table.kind_of(name), self.symbol_table.index_of(name))


    def compile_while(self) -> None:
        """Compiles a while statement."""
        # Reserve both labels now: nested statements also use the counter.
        start_label = "L" + str(self.lable_count)
        end_label = "L" + str(self.lable_count + 1)
        self.lable_count += 2
        self.vm_writer.write_label(start_label)
        # while
        self.tokenizer.advance()
        #  (
        self.tokenizer.advance()
        # compile expression
        self.compile_expression(term_caller=True)
        self.vm_writer.write_arithmetic("not")
        self.vm_writer.write_if(end_label)
        #  )
        self.tokenizer.advance()
        #  {
        self.tokenizer.advance()
        self.compile_statements()
        # go back to loop
        self.vm_writer.write_goto(start_label)
        # exit label
        self.vm_writer.write_label(end_label)

    def compile_if(self) -> None:
        """Compiles a if statement, possibly with a trailing else clause."""
        # if
        self.tokenizer.advance()
        #  (
        self.tokenizer.advance()
        # compile expression
        self.compile_expression(term_caller=True)
        #  )
        self.tokenizer.advance()
        # Reserve both labels now: nested statements also use the counter.
        else_label = "L" + str(self.lable_count)
        end_label = "L" + str(self.lable_count + 1)
        self.lable_count += 2
        # the VM jumps if the condition is false, and Jack jumps if the condition is true, so we'll use not:
        self.vm_writer.write_arithmetic("not")
        self.vm_writer.write_if(else_label)
        self.compile_statements()
        self.vm_writer.write_goto(end_label)
        self.vm_writer.write_label(else_label)
        if self.tokenizer.has_more_tokens():
            self.tokenizer.advance()
            if self.tokenizer.current_token_getter() == "else":
                self.tokenizer.advance()
                self.compile_statements()
                #  }
                self.tokenizer.advance()
        self.vm_writer.write_label(end_label)


    def compile_expression(self, term_caller = False) -> None:
        """Compiles an expression."""
        lhs_term = self.compile_term()
        if lhs_term == "array" and term_caller:
            # read the element now, before any operator is applied to it
            self.vm_writer.write_call("Memory.peek", 1)
            lhs_term = None
        while self.tokenizer.current_token_getter() in ['+', '-', '*', '/', '&', '|', '<', '>', '=', "&lt;", "&gt;", "&amp;"]:
            operator = self.tokenizer.current_token_getter()
            self.tokenizer.advance()
            rhs_term = self.compile_term()
            if rhs_term == "array":
                self.vm_writer.write_call("Memory.peek", 1)
            if operator == '+':
                self.vm_writer.write_arithmetic("add")
            elif operator == '-':
                self.vm_writer.write_arithmetic("sub")
            elif operator == '*':
                self.vm_writer.write_call("Math.multiply", 2)
            elif operator == '/':
                self.vm_writer.write_call("Math.divide", 2)
            elif operator == '&' or operator == "&amp;":
                self.vm_writer.write_arithmetic("and")
            elif operator == '|':
                self.vm_writer.write_arithmetic("or")
            elif operator == '<' or operator == "&lt;":
                self.vm_writer.write_arithmetic("lt")
            elif operator == '>' or operator == "&gt;":
                self.vm_writer.write_arithmetic("gt")
            elif operator == '=' and lhs_term != "array":
                self.vm_writer.write_arithmetic("eq")

        if lhs_term == "array" and (not term_caller) :
            self.vm_writer.write_call("Memory.poke", 2)
            self.vm_writer.write_pop("temp", 0)
            # print("pre advance char : "+self.tokenizer.current_token_getter())


    def compile_term(self) :
        """
        If the current token is an unary operator, we keep it in a list, and we will write it after we finish to write the term. 
        If the current token is "(" we treat it as an expression, and we call compile_expression.
        If the current token is an integerConstant, stringConstant, keywordConstant, or varName, we write it.
        If it is followed by "[" we compile the expression inside the brackets, and then we write the push and pop commands.
        If it is followed by "(" or ".", we treat it as a subroutine call, and we call compile_subroutine_call.
        ~~ Return after advance!! ~~
        ~~ it is mandatory to advance because we need to know the next token. 
        """
        # check if token_type == "stringConstant"
        if self.tokenizer.token_type() == "stringConstant":
            string = self.tokenizer.current_token_getter()
            self.vm_writer.write_push("constant", len(string))
            self.vm_writer.write_call("String.new", 1)
            for char in string:
                self.vm_writer.write_push("constant", ord(char))
                self.vm_writer.write_call("String.appendChar", 2)
            self.tokenizer.advance()
            return
        
        array = False
        # unary operator
        unary_operator_list = []
        while self.tokenizer.current_token_getter() in ["-", "~", "^", "#"]:
            unary_operator_list.append(self.tokenizer.current_token_getter())
            self.tokenizer.advance()
        # expression
        if self.tokenizer.current_token_getter() == "(":
            self.tokenizer.advance()
            self.compile_expression(term_caller=True)
            self.tokenizer.advance()
        else:
            first_term_token = self.tokenizer.current_token_getter()
            self.tokenizer.advance()
            # varName '[' expression ']'
            if self.tokenizer.current_token_getter() == "[":
                array = True
                self.tokenizer.advance()
                self.compile_expression(term_caller=True)
                self.vm_writer.write_push(self.symbol_table.kind_of(first_term_token), self.symbol_table.index_of(first_term_token))
                self.vm_writer.write_arithmetic("add")
                self.tokenizer.advance()
                # self.vm_writer.write_call("Memory.poke", 2)
                # self.vm_writer.write_pop("temp", 0)
                # self.tokenizer.advance()
            # subroutine call
            elif self.tokenizer.current_token_getter() in ["(", "."]:
                self.compile_subroutine_call(first_term_token)
                # self.tokenizer.advance()  
            # integerConstant | stringConstant | keywordConstant | varName   
            else:
                kind = self.symbol_table.kind_of(first_term_token)
                if (first_term_token == "this"):
                    self.vm_writer.write_push("pointer", 0)
                elif kind:
                    self.vm_writer.write_push(kind, self.symbol_table.index_of(first_term_token))
                else:
                    self.vm_writer.write_push("constant", first_term_token)
                # self.tokenizer.advance()
        
        # write the unary operators
        if len(unary_operator_list) > 0:
            if array:
                # apply the operators to the element, not to its address
                self.vm_writer.write_call("Memory.peek", 1)
                array = False
            unary_operator_list.reverse()
            for operator in unary_operator_list:
                if operator == "-":
                    self.vm_writer.write_arithmetic("neg")
                elif operator == "~":
                    self.vm_writer.write_arithmetic("not")
                elif operator == "^":
                    self.vm_writer.write_arithmetic("shiftleft")
                elif operator == "#":
                    self.vm_writer.write_arithmetic("shiftright")

        if array:
            return "array"

    def compile_expression_list(self) -> None:
        """Compiles a (possibly empty) comma-separated list of expressions."""
        # (
        # self.tokenizer.advance()
        while self.tokenizer.current_token_getter() != ")":
            self.compile_expression(term_caller=True)
            if self.tokenizer.current_token_getter() == ",":
                self.tokenizer.advance()
        # )
        self.tokenizer.advance()
        
    def compile_subroutine_call(self, new_name = False) -> None:
        """Compiles a subroutine call."""
        if not new_name:
            name = self.tokenizer.current_token_getter()
            self.tokenizer.advance()
        else:
            name = new_name
        counter = 0
        if self.tokenizer.current_token_getter() == ".":
            if (self.symbol_table.kind_of(name)!=None):
                # method call on an object variable: the object is argument 0
                self.vm_writer.write_push(self.symbol_table.kind_of(name), self.symbol_table.index_of(name))
                counter += 1
                name = self.symbol_table.type_of(name)
            self.tokenizer.advance()
            name += "." + self.tokenizer.current_token_getter()
            self.tokenizer.advance()
        else:
            if name in self.methods:
                counter += 1
                self.vm_writer.write_push("pointer", 0)
            name = self.class_name + "." + name
        self.tokenizer.advance()
        while self.tokenizer.current_token_getter() != ")":
            self.compile_expression(term_caller=True)
            counter += 1
            if self.tokenizer.current_token_getter() == ",":
                self.tokenizer.advance()
        # )
        self.tokenizer.advance()

        self.vm_writer.write_call(name, counter)
        # self.tokenizer.advance()

        # if new_name:
        #     name = new_name
        # else:
        #     name = self.tokenizer.current_token_getter()
        #     self.tokenizer.advance()
        # self.general_compile("subroutineCall", "(", False)
        # self.compile_expression_list()
              