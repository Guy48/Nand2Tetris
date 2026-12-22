"""
This file is part of nand2tetris, as taught in The Hebrew University, and
was written by Aviv Yaish. It is an extension to the specifications given
[here](https://www.nand2tetris.org) (Shimon Schocken and Noam Nisan, 2017),
as allowed by the Creative Common Attribution-NonCommercial-ShareAlike 3.0
Unported [License](https://creativecommons.org/licenses/by-nc-sa/3.0/).
"""
import typing

KEYWORDS = ["class", "constructor", "function", "method", "field", "static", "var", "int", "char", "boolean", "void", "true", "false", "null", "this", "let", "do", "if", "else", "while", "return"]
SYMBOLS = ["{", "}", "(", ")", "[", "]", ".", ",", ";", "+", "-", "*", "/", "&", "|", "<", ">", "=", "~", "^", "#"]
SYMBOLS_DICT = {"<":"&lt;", ">":"&gt;", "&":"&amp;"}

class JackTokenizer:
    """Removes all comments from the input stream and breaks it
    into Jack language tokens, as specified by the Jack grammar.
    
    # Jack Language Grammar

    A Jack file is a stream of characters. If the file represents a
    valid program, it can be tokenized into a stream of valid tokens. The
    tokens may be separated by an arbitrary number of whitespace characters, 
    and comments, which are ignored. There are three possible comment formats: 
    /* comment until closing */ , /** API comment until closing */ , and 
    // comment until the line’s end.

    - ‘xxx’: quotes are used for tokens that appear verbatim (‘terminals’).
    - xxx: regular typeface is used for names of language constructs 
           (‘non-terminals’).
    - (): parentheses are used for grouping of language constructs.
    - x | y: indicates that either x or y can appear.
    - x?: indicates that x appears 0 or 1 times.
    - x*: indicates that x appears 0 or more times.

    ## Lexical Elements

    The Jack language includes five types of terminal elements (tokens).

    - keyword: 'class' | 'constructor' | 'function' | 'method' | 'field' | 
               'static' | 'var' | 'int' | 'char' | 'boolean' | 'void' | 'true' |
               'false' | 'null' | 'this' | 'let' | 'do' | 'if' | 'else' | 
               'while' | 'return'
    - symbol: '{' | '}' | '(' | ')' | '[' | ']' | '.' | ',' | ';' | '+' | 
              '-' | '*' | '/' | '&' | '|' | '<' | '>' | '=' | '~' | '^' | '#'
    - integerConstant: A decimal number in the range 0-32767.
    - StringConstant: '"' A sequence of Unicode characters not including 
                      double quote or newline '"'
    - identifier: A sequence of letters, digits, and underscore ('_') not 
                  starting with a digit. You can assume keywords cannot be
                  identifiers, so 'self' cannot be an identifier, etc'.

    ## Program Structure

    A Jack program is a collection of classes, each appearing in a separate 
    file. A compilation unit is a single class. A class is a sequence of tokens 
    structured according to the following context free syntax:
    
    - class: 'class' className '{' classVarDec* subroutineDec* '}'
    - classVarDec: ('static' | 'field') type varName (',' varName)* ';'
    - type: 'int' | 'char' | 'boolean' | className
    - subroutineDec: ('constructor' | 'function' | 'method') ('void' | type) 
    - subroutineName '(' parameterList ')' subroutineBody
    - parameterList: ((type varName) (',' type varName)*)?
    - subroutineBody: '{' varDec* statements '}'
    - varDec: 'var' type varName (',' varName)* ';'
    - className: identifier
    - subroutineName: identifier
    - varName: identifier

    ## Statements

    - statements: statement*
    - statement: letStatement | ifStatement | whileStatement | doStatement | 
                 returnStatement
    - letStatement: 'let' varName ('[' expression ']')? '=' expression ';'
    - ifStatement: 'if' '(' expression ')' '{' statements '}' ('else' '{' 
                   statements '}')?
    - whileStatement: 'while' '(' 'expression' ')' '{' statements '}'
    - doStatement: 'do' subroutineCall ';'
    - returnStatement: 'return' expression? ';'

    ## Expressions
    
    - expression: term (op term)*
    - term: integerConstant | stringConstant | keywordConstant | varName | 
            varName '['expression']' | subroutineCall | '(' expression ')' | 
            unaryOp term
    - subroutineCall: subroutineName '(' expressionList ')' | (className | 
                      varName) '.' subroutineName '(' expressionList ')'
    - expressionList: (expression (',' expression)* )?
    - op: '+' | '-' | '*' | '/' | '&' | '|' | '<' | '>' | '='
    - unaryOp: '-' | '~' | '^' | '#'
    - keywordConstant: 'true' | 'false' | 'null' | 'this'
    
    Note that ^, # correspond to shiftleft and shiftright, respectively.
    """

    def __init__(self, input_stream: typing.TextIO) -> None:
        """Opens the input stream and gets ready to tokenize it.

        Args:
            input_stream (typing.TextIO): input stream.
        """
        # read all the lines of the input:
        self.input_lines = input_stream.read().splitlines()
        self.line_index = 0
        self.max_line_index = len(self.input_lines) - 1
        self.current_token = ""

        # line_num = -1
        # input_lines_cp = self.input_lines.copy()
        # for line in input_lines_cp:
        #     line_num += 1
        #     clean_line = line.replace(" ", "")
        #     if clean_line.startswith("/") or clean_line.startswith("*") or clean_line in ["\n", ""]:
        #         self.input_lines.remove(line)
        #         self.max_line_index -= 1
        #         continue
        #     max_line = line_num
        # self.max_line_index += max_line
        self.line = self.input_lines[self.line_index]

    def has_more_tokens(self) -> bool:
        """Do we have more tokens in the input?
        Returns:
            bool: True if there are more tokens, False otherwise.
        """
        if not self.skipping():
            return False
        if(self.line_index == self.max_line_index and (not self.line) or self.line_index > self.max_line_index):
            return False
        return True

    def advance(self) -> None:
        """Gets the next token from the input and makes it the current token. 
        This method should be called if has_more_tokens() is true. 
        Initially there is no current token.
        """

        self.skipping()

        if self.line[0] == '"':
            self.line = self.line[1:]
            self.current_token = "\""
            while self.line[0] != "\"":
                self.current_token += self.line[0]
                self.line = self.line[1:]
            self.current_token += self.line[0]
            self.line = self.line[1:]
            return

        current_word = self.line.split()[0]
        self.current_token = current_word
        # check if the current word entails a symbol.
        # if it does, we need to split it into multiple tokens.
        if current_word[0] in SYMBOLS:
            self.current_token = current_word[0]
        else:
            for i in range(1,len(current_word)):
                if current_word[i] in SYMBOLS:
                    self.current_token = current_word[:i]
                    break

        self.line = self.line[len(self.current_token):]
        
    def __comment_remove(self) -> bool:
        """Removes comments from the line.
        return True if there was a comment, False otherwise."""
        if self.line.startswith("//"):
            self.line_index += 1
            self.line = self.input_lines[self.line_index]
            return True
        if self.line.startswith("/*"):
            if self.line.find("*/") != -1:
                self.line = self.line[self.line.find("*/")+2:]
                return True
            else:
                while self.line.find("*/") == -1:
                    self.line_index += 1
                    self.line = self.input_lines[self.line_index]
                self.line = self.line[self.line.find("*/")+2:]
                return True
        return False
        

    def __whitespace_remove(self) -> bool:
        """Removes leading and trailing whitespace from the line.
        return True if there was leading whitespace, False otherwise."""
        ret = False
        if len(self.line) > 0 and (self.line[0] == " " or self.line[0] == "\t" or self.line[0] == "\r" or self.line[0] == "   "):
            ret = True
        while len(self.line) > 0 and (self.line[0] == " " or self.line[0] == "\t" or self.line[0] == "\r" or self.line[0] == "   "):
            self.line = self.line[1:]
        return ret

    def skipping(self) -> bool:
        """Skips the line if it is empty, a comment, or begins with a whitespace.
        return False if it's the end of the file."""
        while True:
            if (not self.line) or (self.line == "\n") :
                if self.line_index == self.max_line_index:
                    return False
                self.line_index += 1
                self.line = self.input_lines[self.line_index]
                continue     
            if self.__whitespace_remove() or self.__comment_remove():
                continue
            break
        return True

    def token_type(self) -> str:
        """
        Returns:
            str: the type of the current token, can be
            "KEYWORD", "SYMBOL", "IDENTIFIER", "INT_CONST", "STRING_CONST"
        """
        if self.current_token in SYMBOLS:
            return "symbol"
        if self.current_token in KEYWORDS:
            return "keyword"
        if self.current_token.isdigit():
            return "integerConstant"
        if self.current_token[0] == '"' and self.current_token[-1] == '"':
            return "stringConstant"
        return "identifier"
    

    def keyword(self) -> str:
        """
        Returns:
            str: the keyword which is the current token.
            Should be called only when token_type() is "KEYWORD".
            Can return "CLASS", "METHOD", "FUNCTION", "CONSTRUCTOR", "INT", 
            "BOOLEAN", "CHAR", "VOID", "VAR", "STATIC", "FIELD", "LET", "DO", 
            "IF", "ELSE", "WHILE", "RETURN", "TRUE", "FALSE", "NULL", "THIS"
        """
        return self.current_token

    def symbol(self) -> str:
        """
        Returns:
            str: the character which is the current token.
            Should be called only when token_type() is "SYMBOL".
            Recall that symbol was defined in the grammar like so:
            symbol: '{' | '}' | '(' | ')' | '[' | ']' | '.' | ',' | ';' | '+' | 
              '-' | '*' | '/' | '&' | '|' | '<' | '>' | '=' | '~' | '^' | '#'
        """
        if self.current_token in SYMBOLS_DICT:
            return SYMBOLS_DICT[self.current_token]
        return self.current_token

    def identifier(self) -> str:
        """
        Returns:
            str: the identifier which is the current token.
            Should be called only when token_type() is "IDENTIFIER".
            Recall that identifiers were defined in the grammar like so:
            identifier: A sequence of letters, digits, and underscore ('_') not 
                  starting with a digit. You can assume keywords cannot be
                  identifiers, so 'self' cannot be an identifier, etc'.
        """
        return self.current_token

    def int_val(self) -> str:
        """
        Returns:
            str: the integer value of the current token.
            Should be called only when token_type() is "INT_CONST".
            Recall that integerConstant was defined in the grammar like so:
            integerConstant: A decimal number in the range 0-32767.
        """
        return self.current_token

    def string_val(self) -> str:
        """
        Returns:
            str: the string value of the current token, without the double 
            quotes. Should be called only when token_type() is "STRING_CONST".
            Recall that StringConstant was defined in the grammar like so:
            StringConstant: '"' A sequence of Unicode characters not including 
                      double quote or newline '"'
        """
        return self.current_token[1:-1]

    def current_token_getter(self) -> str:
        """
        Returns:
            str: the current token.
        """
        if self.token_type() == "symbol":
            return self.symbol()
        if self.token_type() == "keyword":
            return self.keyword()
        if self.token_type() == "identifier":
            return self.identifier()
        if self.token_type() == "integerConstant":
            return self.int_val()
        if self.token_type() == "stringConstant":
            return self.string_val()
        return self.current_token
        
        