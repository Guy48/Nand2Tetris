"""
This file is part of nand2tetris, as taught in The Hebrew University, and
was written by Aviv Yaish. It is an extension to the specifications given
[here](https://www.nand2tetris.org) (Shimon Schocken and Noam Nisan, 2017),
as allowed by the Creative Common Attribution-NonCommercial-ShareAlike 3.0
Unported [License](https://creativecommons.org/licenses/by-nc-sa/3.0/).
"""
import typing

# List of all VM command types and their corresponding string values.
COMMAND_DICT = {
    "@": "A_COMMAND",
    "(": "L_COMMAND",
    "if-goto": "C_IF",
    "goto": "C_GOTO",
    "label": "C_LABEL",
    "function": "C_FUNCTION",
    "call": "C_CALL",
    "return": "C_RETURN",
    "push": "C_PUSH",
    "pop": "C_POP"
}

class Parser:
    """
    # Parser
    
    Handles the parsing of a single .vm file, and encapsulates access to the
    input code. It reads VM commands, parses them, and provides convenient 
    access to their components. 
    In addition, it removes all white space and comments.

    ## VM Language Specification

    A .vm file is a stream of characters. If the file represents a
    valid program, it can be translated into a stream of valid assembly 
    commands. VM commands may be separated by an arbitrary number of whitespace
    characters and comments, which are ignored. Comments begin with "//" and
    last until the line's end.
    The different parts of each VM command may also be separated by an arbitrary
    number of non-newline whitespace characters.

    - Arithmetic commands:
      - add, sub, and, or, eq, gt, lt
      - neg, not, shiftleft, shiftright
    - Memory segment manipulation:
      - push <segment> <number>
      - pop <segment that is not constant> <number>
      - <segment> can be any of: argument, local, static, constant, this, that, 
                                 pointer, temp
    - Branching (only relevant for project 8):
      - label <label-name>
      - if-goto <label-name>
      - goto <label-name>
      - <label-name> can be any combination of non-whitespace characters.
    - Functions (only relevant for project 8):
      - call <function-name> <n-args>
      - function <function-name> <n-vars>
      - return
    """

    def __init__(self, input_file: typing.TextIO) -> None:
        """Gets ready to parse the input file.

        Args:
            input_file (typing.TextIO): input file.
        """
        input_lines = input_file.read().splitlines()
        self.input_lines = input_lines
        self.current_line = 0
        self.current_instruction = None
        self.max_command_line = 0

        line_num = -1
        for line in input_lines:
            line_num += 1
            line = line.replace(" ", "")
            if line.startswith("//") or line in ["\n", ""]:
                continue
            self.max_command_line = line_num

        

    def has_more_commands(self) -> bool:
        """Are there more commands in the input?

        Returns:
            bool: True if there are more commands, False otherwise.
        """
        return self.current_line < self.max_command_line + 1

    def advance(self) -> None:
        """Reads the next command from the input and makes it the current 
        command. Should be called only if has_more_commands() is true. Initially
        there is no current command.
        """
        self.current_instruction = self.input_lines[self.current_line]
        self.current_line += 1
        
        # remove comments
        comment_index = self.current_instruction.find("//")
        if comment_index != -1:
            self.current_instruction = self.current_instruction[:comment_index]
        
        # remove whitespace
        no_spaces_instruction = self.current_instruction.replace(" ", "")
        if not no_spaces_instruction:
            self.advance()

    def command_type(self) -> str:
        """
        Returns:
            str: the type of the current VM command.
            "C_ARITHMETIC" is returned for all arithmetic commands.
            For other commands, can return:
            "C_PUSH", "C_POP", "C_LABEL", "C_GOTO", "C_IF", "C_FUNCTION",
            "C_RETURN", "C_CALL".
        """
        # Use the get method of the dictionary which allows a default value if the key is not found
        return next((v for k, v in COMMAND_DICT.items() if 
                             self.current_instruction.startswith(k)), "C_ARITHMETIC")

    def arg1(self) -> str:
        """
        Returns:
            str: the first argument of the current command. In case of 
            "C_ARITHMETIC", the command itself (add, sub, etc.) is returned. 
            Should not be called if the current command is "C_RETURN".
        """
        if len (self.current_instruction.split()) == 1:
            command =  self.current_instruction
        else:
            command= self.current_instruction.split()[1]
        command=command.replace(" ", "")
        return command.replace("	", "")

    def arg2(self) -> int:
        """
        Returns:
            int: the second argument of the current command. Should be
            called only if the current command is "C_PUSH", "C_POP", 
            "C_FUNCTION" or "C_CALL".
        """
        return int(self.current_instruction.split()[2])
        
