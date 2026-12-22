"""
This file is part of nand2tetris, as taught in The Hebrew University, and
was written by Aviv Yaish. It is an extension to the specifications given
[here](https://www.nand2tetris.org) (Shimon Schocken and Noam Nisan, 2017),
as allowed by the Creative Common Attribution-NonCommercial-ShareAlike 3.0
Unported [License](https://creativecommons.org/licenses/by-nc-sa/3.0/).
"""
import typing


class Parser:
    """Encapsulates access to the input code. Reads an assembly program
    by reading each command line-by-line, parses the current command,
    and provides convenient access to the commands components (fields
    and symbols). In addition, removes all white space and comments.
    """

    def __init__(self, input_file: typing.TextIO) -> None:
        """Opens the input file and gets ready to parse it.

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
        """Reads the next command from the input and makes it the current command.
        Should be called only if has_more_commands() is true.
        """
        self.current_instruction = self.input_lines[self.current_line]
        self.current_line += 1
        
        # remove comments
        comment_index = self.current_instruction.find("//")
        if comment_index != -1:
            self.current_instruction = self.current_instruction[:comment_index]
        
        # remove whitespace
        self.current_instruction = self.current_instruction.replace(" ", "")
        if not self.current_instruction:
            self.advance()

    def command_type(self) -> str:
        """
        Returns:
            str: the type of the current command:
            "A_COMMAND" for @Xxx where Xxx is either a symbol or a decimal number
            "C_COMMAND" for dest=comp;jump
            "EXTENDED_C_COMMAND" for dest=<<comp>>;jump
            "L_COMMAND" (actually, pseudo-command) for (Xxx) where Xxx is a symbol
        """
        if self.current_instruction.startswith("@"):
            return "A_COMMAND"
        elif self.current_instruction.startswith("("):
            return "L_COMMAND"
        elif any(sign in self.current_instruction for sign in ["<<", ">>"]):
            return "EXTENDED_C_COMMAND"
        return "C_COMMAND"

    def symbol(self) -> str:
        """
        Returns:
            str: the symbol or decimal Xxx of the current command @Xxx or
            (Xxx). Should be called only when command_type() is "A_COMMAND" or 
            "L_COMMAND".
        """
        return self.current_instruction.strip("@()")

    def dest(self) -> str:
        """
        Returns:
            str: the dest mnemonic in the current C-command. Should be called 
            only when commandType() is "C_COMMAND".
        """
        # Note that the dest is null, there is no "=".
        if "=" not in self.current_instruction:
            return ""
        return self.current_instruction.split("=")[0]

    def comp(self) -> str:
        """
        Returns:
            str: the comp mnemonic in the current C-command. Should be called 
            only when commandType() is "C_COMMAND".
        """
        # Note that the dest is null, there is no "=". 
        return self.current_instruction.split("=")[-1].split(";")[0]

    def jump(self) -> str:
        """
        Returns:
            str: the jump mnemonic in the current C-command. Should be called 
            only when commandType() is "C_COMMAND".
        """
        # Note that the jump is null, there is no ";".
        if ";" not in self.current_instruction:
            return ""
        return self.current_instruction.split(";")[-1]
