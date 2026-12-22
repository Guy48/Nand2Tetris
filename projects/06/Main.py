"""
This file is part of nand2tetris, as taught in The Hebrew University, and
was written by Aviv Yaish. It is an extension to the specifications given
[here](https://www.nand2tetris.org) (Shimon Schocken and Noam Nisan, 2017),
as allowed by the Creative Common Attribution-NonCommercial-ShareAlike 3.0
Unported [License](https://creativecommons.org/licenses/by-nc-sa/3.0/).
"""
import os
import sys
import typing
from SymbolTable import SymbolTable
from Parser import Parser
from Code import Code

##############
## Constants #
##############

INIT_RAM_ADDRESS = 16
INIT_ROM_ADDRESS = 0

A_COMMAND = "A_COMMAND"
C_COMMAND = "C_COMMAND"
L_COMMAND = "L_COMMAND"
EXTENDED_C_COMMAND = "EXTENDED_C_COMMAND"

COMMANDS_PREFIX = {
    A_COMMAND : "0", 
    C_COMMAND : "111", 
    L_COMMAND : "", 
    EXTENDED_C_COMMAND : "101"
}

A_COMMAND_PREFIX = "0"
C_COMMAND_PREFIX = "111"

COMMAND_LENGTH = 16

###############
## Functions ##
###############

def assemble_file(
        input_file: typing.TextIO, output_file: typing.TextIO) -> None:
    """Assembles a single file.

    Args:
        input_file (typing.TextIO): the file to assemble.
        output_file (typing.TextIO): writes all output to this file.
    """
    # Your code goes here!
    # A good place to start is to initialize a new Parser object:
    # parser = Parser(input_file)
    # Note that you can write to output_file like so:
    # output_file.write("Hello world! \n")
    parser = Parser(input_file)
    code = Code()
    symbol_table = SymbolTable()

    # First Pass
    rom_address = INIT_ROM_ADDRESS
    while parser.has_more_commands():
        parser.advance()
        if parser.command_type() == L_COMMAND:
            symbol_table.add_entry(parser.symbol(), rom_address)
        else:
            rom_address += 1
    
    # Second Pass
    parser.current_line = 0
    ram_address = INIT_RAM_ADDRESS
    while parser.has_more_commands():
        parser.advance()
        output_file.write(COMMANDS_PREFIX[parser.command_type()])
        if parser.command_type() == A_COMMAND:
            if parser.symbol().isdigit():
                # Remove the '0b' prefix and pad with zeros to 15 bits.
                output_file.write(bin(int(parser.symbol()))[2:].zfill(COMMAND_LENGTH-1))
            else:
                if symbol_table.contains(parser.symbol()):
                    output_file.write(bin(symbol_table.get_address(parser.symbol()))[2:].zfill(COMMAND_LENGTH-1))
                else:
                    symbol_table.add_entry(parser.symbol(), ram_address)
                    output_file.write(bin(ram_address)[2:].zfill(COMMAND_LENGTH-1))
                    ram_address += 1

            output_file.write("\n")
        elif parser.command_type() in [C_COMMAND, EXTENDED_C_COMMAND]:
            c_command = code.comp(parser.comp())
            if parser.dest():
                c_command = c_command + code.dest(parser.dest())
            else:
                c_command = c_command + "000"
            if parser.jump():
                c_command = c_command + code.jump(parser.jump())
            else:
                c_command = c_command + "000"

            output_file.write(c_command)
            output_file.write("\n")


if "__main__" == __name__:
    # Parses the input path and calls assemble_file on each input file.
    # This opens both the input and the output files!
    # Both are closed automatically when the code finishes running.
    # If the output file does not exist, it is created automatically in the
    # correct path, using the correct filename.
    if not len(sys.argv) == 2:
        sys.exit("Invalid usage, please use: Assembler <input path>")
    argument_path = os.path.abspath(sys.argv[1])
    if os.path.isdir(argument_path):
        files_to_assemble = [
            os.path.join(argument_path, filename)
            for filename in os.listdir(argument_path)]
    else:
        files_to_assemble = [argument_path]
    for input_path in files_to_assemble:
        filename, extension = os.path.splitext(input_path)
        if extension.lower() != ".asm":
            continue
        output_path = filename + ".hack"
        with open(input_path, 'r') as input_file, \
                open(output_path, 'w') as output_file:
            assemble_file(input_file, output_file)
