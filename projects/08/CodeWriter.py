"""
This file is part of nand2tetris, as taught in The Hebrew University, and
was written by Aviv Yaish. It is an extension to the specifications given
[here](https://www.nand2tetris.org) (Shimon Schocken and Noam Nisan, 2017),
as allowed by the Creative Common Attribution-NonCommercial-ShareAlike 3.0
Unported [License](https://creativecommons.org/licenses/by-nc-sa/3.0/).
"""
import typing

COMP_ACTION_LABEL = "COMP_ACTION"
X_POS_LABEL = "X_POS"
UNIARY_COMP_LABEL = "UNIARY_COMP"
ENDING_LABEL = "ENDING"
SUCCESS_LABEL = "SUCCESS"
KNOWN_SEGMENTS = ["SP", "LCL", "ARG", "THIS", "THAT"]


class CodeWriter:
    """Translates VM commands into Hack assembly code."""

    # Shared by all instances (one per .vm file), so labels stay unique.
    label_counter = 0

    def __init__(self, output_stream: typing.TextIO) -> None:
        """Initializes the CodeWriter.

        Args:
            output_stream (typing.TextIO): output stream.
        """

        self.output_stream = output_stream
        self.file_name = ""
        self.current_function = "Kristin"
        self.call_counter = 0

    def set_file_name(self, filename: str) -> None:
        """Informs the code writer that the translation of a new VM file is 
        started.

        Args:
            filename (str): The name of the VM file.
        """
        self.file_name = filename

    def __unary_operation(self, next_command: str) -> None:
        """
        Writes the assembly code gets a number from the stack. 
        It then does the next command.
        """
        self.output_stream.write("@SP\n")
        self.output_stream.write("A=M-1\n")
        self.output_stream.write("D=M\n")
        self.output_stream.write("{}\n".format(next_command))

    def __binary_operation(self, next_command: str) -> None:
        """
        Writes the assembly code gets two numbers from the stack command.
        Used in almost all atithmetic commands.
        """
        # Get the first number from the stack,
        self.__unary_operation("@SP")
        # Get the second number from the stack,
        self.output_stream.write("M=M-1\n")
        self.output_stream.write("A=M-1\n")
        # Do the next command
        self.output_stream.write("{}\n".format(next_command))
    
    def __comp_operation(self, compare_cmd: str) -> None:
        """
        Writes the assembly code gets two numbers from the stack command
        and compares them using the given compare command.

        Args:
            compare_cmd (str): the comparison command.
        """
        # Compare the two numbers according to the given command.
        # Assuming you have a counter to generate unique labels
        unique_xpos_label = "{}_{}".format(X_POS_LABEL,self.label_counter)
        unique_comp_label = "{}_{}".format(COMP_ACTION_LABEL,self.label_counter)
        unique_uniary_comp_label = "{}_{}".format(UNIARY_COMP_LABEL,self.label_counter)
        unique_ending_label = "{}_{}".format(ENDING_LABEL,self.label_counter)
        unique_success_label = "{}_{}".format(SUCCESS_LABEL,self.label_counter)
        
        CodeWriter.label_counter += 1
        
        self.output_stream.write("@SP\n")
        self.output_stream.write("M=M-1\n")
        self.output_stream.write("A=M-1\n")
        self.output_stream.write("D=M\n")

        ############################################
        # Logic against overflow. It goes like this:
        #
        #  if x >= 0 :
        #      if y >= 0:
        #          return compare(x-y)
        #      else:
        #          return compare(1)
        #  else:
        #      if y > 0:
        #          return compare(-y)
        #      else:
        #          return compare(x-y)
        ############################################

        # if x>=0
        self.output_stream.write("@{}\n".format(unique_xpos_label))
        self.output_stream.write("D;JGE\n")
        # elif y>0

        self.output_stream.write("@SP\n")
        self.output_stream.write("A=M\n")
        self.output_stream.write("D=-M\n")

        self.output_stream.write("@{}\n".format(unique_uniary_comp_label))
        self.output_stream.write("-D;JGT\n")
        # else
        self.output_stream.write("D=-D\n")
        self.output_stream.write("@{}\n".format(unique_comp_label))
        self.output_stream.write("0;JMP\n")

        # if x>=0 then
        self.output_stream.write("({})\n".format(unique_xpos_label))
        # if y>=0
        self.output_stream.write("@SP\n")
        self.output_stream.write("A=M\n")
        self.output_stream.write("D=M\n")

        self.output_stream.write("@{}\n".format(unique_comp_label))
        self.output_stream.write("D;JGE\n")
        self.output_stream.write("D=1\n")
        self.output_stream.write("@{}\n".format(unique_uniary_comp_label))
        self.output_stream.write("0;JMP\n")

        self.output_stream.write("({})\n".format(unique_uniary_comp_label))
        self.output_stream.write("@{}\n".format(unique_success_label))
        self.output_stream.write("D;{}\n".format(compare_cmd))
        self.output_stream.write("@SP\n")
        self.output_stream.write("A=M-1\n")
        self.output_stream.write("M=0\n")
        self.output_stream.write("@{}\n".format(unique_ending_label))
        self.output_stream.write("0;JMP\n")

        self.output_stream.write("({})\n".format(unique_comp_label))
        self.output_stream.write("@SP\n")
        self.output_stream.write("A=M-1\n")
        self.output_stream.write("D=M-D\n")
        self.output_stream.write("@{}\n".format(unique_success_label))
        self.output_stream.write("D;{}\n".format(compare_cmd))
        self.output_stream.write("@SP\n")
        self.output_stream.write("A=M-1\n")
        self.output_stream.write("M=0\n")
        self.output_stream.write("@{}\n".format(unique_ending_label))
        self.output_stream.write("0;JMP\n")

        self.output_stream.write("({})\n".format(unique_success_label))
        self.output_stream.write("@SP\n")
        self.output_stream.write("A=M-1\n")
        self.output_stream.write("M=-1\n")
        self.output_stream.write("({})\n".format(unique_ending_label))
        
        
    def write_arithmetic(self, command: str) -> None:
        """Writes assembly code that is the translation of the given 
        arithmetic command. For the commands eq, lt, gt, you should correctly
        compare between all numbers our computer supports, and we define the
        value "true" to be -1, and "false" to be 0.

        Args:
            command (str): an arithmetic command.
        """
        command_dict = {
            "not": (self.__unary_operation, "M=!M"),
            "neg": (self.__unary_operation, "M=-M"),
            "shiftleft": (self.__unary_operation, "M=M<<"),
            "shiftright": (self.__unary_operation, "M=M>>"),
            "add": (self.__binary_operation, "M=M+D"),
            "sub": (self.__binary_operation, "M=M-D"),
            "and": (self.__binary_operation, "M=M&D"),
            "or": (self.__binary_operation, "M=M|D"),
            "eq": (self.__comp_operation, "JEQ"),
            "gt": (self.__comp_operation, "JGT"),
            "lt": (self.__comp_operation, "JLT")
        }
        # Get the function and argument from the dictionary
        func, arg = command_dict.get(command)
        func(arg)
            
    def __write_pop(self, segment: str, index: int, pointer: bool, static:bool) -> None:
        """
        Writes the assembly code that pops the top of the stack and stores it
        in the given segment and index.
        If the segment is a known segment, the value is stored in the segment
        plus the index. Otherwise, the value is stored in the segment at the
        given index.
        """
        # Set the value in the given segment and index
        self.output_stream.write("@{}\n".format(index))
        self.output_stream.write("D=A\n")
        self.output_stream.write("@{}\n".format(segment))
        if segment in KNOWN_SEGMENTS and not pointer:
            self.output_stream.write("D=D+M\n")
        elif not static:
            self.output_stream.write("D=D+A\n")
        else:
            self.output_stream.write("D=A\n")
        self.output_stream.write("@R13\n")
        self.output_stream.write("M=D\n")

        # Get the value from the stack
        self.output_stream.write("@SP\n")
        self.output_stream.write("M=M-1\n")
        self.output_stream.write("A=M\n")
        self.output_stream.write("D=M\n")

        # Pop the value from the stack
        self.output_stream.write("@R13\n")
        self.output_stream.write("A=M\n")
        self.output_stream.write("M=D\n")
    
    def __write_push(self, segment: str, index: int, pointer: bool, static:bool) -> None:
        """
        Writes the assembly code that pushes the given segment and index to the
        stack.
        """
        # Get the value from the given segment and index
        self.output_stream.write("@{}\n".format(index))
        self.output_stream.write("D=A\n")
        self.output_stream.write("@{}\n".format(segment))
        if segment in KNOWN_SEGMENTS and not pointer:
            self.output_stream.write("A=M+D\n")
        elif not static:
            self.output_stream.write("A=A+D\n")
        else:
            self.output_stream.write("D=A\n")
        self.output_stream.write("D=M\n")
        # Push the value to the stack
        self.output_stream.write("@SP\n")
        self.output_stream.write("A=M\n")
        self.output_stream.write("M=D\n")
        self.output_stream.write("@SP\n")
        self.output_stream.write("M=M+1\n")

    def write_push_pop(self, command: str, segment: str, index: int) -> None:
        """Writes assembly code that is the translation of the given 
        command, where command is either C_PUSH or C_POP.

        Args:
            command (str): "C_PUSH" or "C_POP".
            segment (str): the memory segment to operate on.
            index (int): the index in the memory segment.
        """
        # Your code goes here!
        # Note: each reference to "static i" appearing in the file Xxx.vm should
        # be translated to the assembly symbol "Xxx.i". In the subsequent
        # assembly process, the Hack assembler will allocate these symbolic
        # variables to the RAM, starting at address 16.
        segment_dict = {
            "local": "LCL",
            "argument": "ARG",
            "this": "THIS",
            "that": "THAT",
            "temp": "R5",
            "static": self.file_name + ".{}".format(index)
        }
        pointer = False
        static = segment == "static"
        if segment == "pointer":
            segment = "this" if index == 0 else "that"
            index=0
            pointer = True
        if command == "C_PUSH":
            if segment == "constant":
                self.output_stream.write("@{}\n".format(index))
                self.output_stream.write("D=A\n")
                self.output_stream.write("@SP\n")
                self.output_stream.write("A=M\n")
                self.output_stream.write("M=D\n")
                # Push the value to the stack
                self.output_stream.write("@SP\n")
                self.output_stream.write("M=M+1\n")
            elif segment in segment_dict:
                self.__write_push(segment_dict[segment], index, pointer, static)
        elif command == "C_POP":
            if segment in segment_dict:
                self.__write_pop(segment_dict[segment], index, pointer, static)


    def write_init(self) -> None:
        """Writes assembly code that effects the VM initialization, also called
        "bootstrap code". This code must be placed at the beginning of the
        output file.
        """
        # This is irrelevant for project 7,
        # you will implement this in project 8!
        self.output_stream.write("@256\n")
        self.output_stream.write("D=A\n")
        self.output_stream.write("@SP\n")
        self.output_stream.write("M=D\n")
        self.write_call("Sys.init", 0)


    def write_label(self, label: str) -> None:
        """Writes assembly code that affects the label command. 
        Let "Xxx.foo" be a function within the file Xxx.vm. The handling of
        each "label bar" command within "Xxx.foo" generates and injects the symbol
        "Xxx.foo$bar" into the assembly code stream.
        When translating "goto bar" and "if-goto bar" commands within "foo",
        the label "Xxx.foo$bar" must be used instead of "bar".

        Args:
            label (str): the label to write.
        """
        self.output_stream.write("({}.{}${})\n".format(self.file_name, self.current_function, label))

        
    def write_goto(self, label: str) -> None:
        """Writes assembly code that affects the goto command.

        Args:
            label (str): the label to go to.
        """
        self.output_stream.write("@{}.{}${}\n".format(self.file_name, self.current_function, label))
        self.output_stream.write("0;JMP\n")

    
    def write_if(self, label: str) -> None:
        """Writes assembly code that affects the if-goto command. 

        Args:
            label (str): the label to go to.
        """
        self.output_stream.write("@SP\n")
        self.output_stream.write("M=M-1\n")
        self.output_stream.write("A=M\n")
        self.output_stream.write("D=M\n")
        self.output_stream.write("@{}.{}${}\n".format(self.file_name, self.current_function, label))
        self.output_stream.write("D;JNE\n")
        
    
    def write_function(self, function_name: str, n_vars: int) -> None:
        """Writes assembly code that affects the function command. 
        The handling of each "function Xxx.foo" command within the file Xxx.vm
        generates and injects a symbol "Xxx.foo" into the assembly code stream,
        that labels the entry-point to the function's code.
        In the subsequent assembly process, the assembler translates this 
        symbol into the physical address where the function code starts.

        Args:
            function_name (str): the name of the function.
            n_vars (int): the number of local variables of the function.
        """
        # This is irrelevant for project 7,
        # you will implement this in project 8!
        # The pseudo-code of "function function_name n_vars" is:
        # (function_name)       // injects a function entry label into the code
        # repeat n_vars times:  // n_vars = number of local variables
        #   push constant 0     // initializes the local variables to 0
        self.current_function = function_name
        self.output_stream.write("({})\n".format(function_name))
        for _ in range(n_vars):
            self.write_push_pop("C_PUSH", "constant", 0)
        self.call_counter = 0
        
    
    def write_call(self, function_name: str, n_args: int) -> None:
        """Writes assembly code that affects the call command. 
        Let "Xxx.foo" be a function within the file Xxx.vm.
        The handling of each "call" command within Xxx.foo's code generates and
        injects a symbol "Xxx.foo$ret.i" into the assembly code stream, where
        "i" is a running integer (one such symbol is generated for each "call"
        command within "Xxx.foo").
        This symbol is used to mark the return address within the caller's 
        code. In the subsequent assembly process, the assembler translates this
        symbol into the physical memory address of the command immediately
        following the "call" command.

        Args:
            function_name (str): the name of the function to call.
            n_args (int): the number of arguments of the function.
        """
        # This is irrelevant for project 7,
        # you will implement this in project 8!
        # The pseudo-code of "call function_name n_args" is:
        # push return_address   // generates a label and pushes it to the stack
        # push LCL              // saves LCL of the caller
        # push ARG              // saves ARG of the caller
        # push THIS             // saves THIS of the caller
        # push THAT             // saves THAT of the caller
        # ARG = SP-5-n_args     // repositions ARG
        # LCL = SP              // repositions LCL
        # goto function_name    // transfers control to the callee
        # (return_address)      // injects the return address label into the code
        self.output_stream.write("@{}.{}$ret.{}\n".format(self.file_name, self.current_function, self.call_counter))
        self.output_stream.write("D=A\n")
        self.output_stream.write("@SP\n")
        self.output_stream.write("M=M+1\n")
        self.output_stream.write("A=M-1\n")
        self.output_stream.write("M=D\n")
        for segment in ["LCL", "ARG", "THIS", "THAT"]:
            self.output_stream.write("@{}\n".format(segment))
            self.output_stream.write("D=M\n")
            self.output_stream.write("@SP\n")
            self.output_stream.write("M=M+1\n")
            self.output_stream.write("A=M-1\n")
            self.output_stream.write("M=D\n")
        self.output_stream.write("@SP\n")
        self.output_stream.write("D=M\n")
        self.output_stream.write("@5\n")
        self.output_stream.write("D=D-A\n")
        self.output_stream.write("@{}\n".format(n_args))
        self.output_stream.write("D=D-A\n")
        self.output_stream.write("@ARG\n")
        self.output_stream.write("M=D\n")
        self.output_stream.write("@SP\n")  
        self.output_stream.write("D=M\n")
        self.output_stream.write("@LCL\n")
        self.output_stream.write("M=D\n")
        self.output_stream.write("@{}\n".format(function_name))
        self.output_stream.write("0;JMP\n")
        self.write_label("ret.{}".format(self.call_counter))
        self.call_counter += 1


    def write_return(self) -> None:
        """Writes assembly code that affects the return command."""
        # This is irrelevant for project 7,
        # you will implement this in project 8!
        # The pseudo-code of "return" is:
        # frame = LCL                   // frame is a temporary variable
        # return_address = *(frame-5)   // puts the return address in a temp var
        # *ARG = pop()                  // repositions the return value for the caller
        # SP = ARG + 1                  // repositions SP for the caller
        # THAT = *(frame-1)             // restores THAT for the caller
        # THIS = *(frame-2)             // restores THIS for the caller
        # ARG = *(frame-3)              // restores ARG for the caller
        # LCL = *(frame-4)              // restores LCL for the caller
        # goto return_address           // go to the return address
        self.output_stream.write("@LCL\n")
        self.output_stream.write("D=M\n")
        self.output_stream.write("@R13\n")
        self.output_stream.write("M=D\n")
        self.output_stream.write("@5\n")
        self.output_stream.write("A=D-A\n")
        self.output_stream.write("D=M\n")
        self.output_stream.write("@R14\n")
        self.output_stream.write("M=D\n")
        self.output_stream.write("@SP\n")
        self.output_stream.write("M=M-1\n")
        self.output_stream.write("A=M\n")
        self.output_stream.write("D=M\n")
        self.output_stream.write("@ARG\n")
        self.output_stream.write("A=M\n")
        self.output_stream.write("M=D\n")
        self.output_stream.write("@ARG\n")
        self.output_stream.write("D=M+1\n")
        self.output_stream.write("@SP\n")
        self.output_stream.write("M=D\n")
        for segment in ["THAT", "THIS", "ARG", "LCL"]:
            self.output_stream.write("@R13\n")
            self.output_stream.write("M=M-1\n")
            self.output_stream.write("A=M\n")
            self.output_stream.write("D=M\n")
            self.output_stream.write("@{}\n".format(segment))
            self.output_stream.write("M=D\n")
        self.output_stream.write("@R14\n")
        self.output_stream.write("A=M\n")
        self.output_stream.write("0;JMP\n")
        
