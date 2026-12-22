# Nand2Tetris

My implementation of the [nand2tetris](https://www.nand2tetris.org) course, as taught at the
Hebrew University of Jerusalem. Starting from a single NAND gate, the course builds a complete
computer, then the toolchain that compiles a high-level object-based language (Jack) down to that
computer's machine code. Each project is built on the layer completed in the one before it.

The Hebrew University version adds shift operations at every layer: `ShiftLeft` / `ShiftRight`
chips, CPU instructions such as `M=M<<` and `D=D>>`, the VM commands `shiftleft` / `shiftright`,
and the Jack unary operators `^` (shift left) and `#` (shift right).

## Hardware

### [01 · Boolean logic](01)
Not, And, Or, Xor, Mux and DMux, plus their 16-bit and multi-way versions, all built from NAND
gates in HDL. Every later chip is made from these. Shows logic design from first principles, and
testing hardware against test scripts in a simulator.

### [02 · Boolean arithmetic](02)
Half and full adders, a 16-bit adder and incrementer, and the ALU at the heart of the CPU, plus
the `ShiftLeft` / `ShiftRight` chips. Built from the gates of project 01. Shows two's-complement
arithmetic, and how a few control bits select every computation the CPU can perform.

### [03 · Sequential logic](03)
A 1-bit register, a 16-bit register, RAM from 8 up to 16K words, and the program counter, built
around the clocked data flip-flop. Adds state and memory to the combinational chips of 01–02.
Shows clocked design and building large memories hierarchically from small ones.

### [04 · Machine language](04)
Programs written directly in Hack assembly: multiplication, a keyboard-driven screen fill, and
swapping the minimum and maximum of an array. Comes before the CPU is built, to learn the
instruction set from the programmer's side. Shows low-level programming with registers, pointers
and memory-mapped I/O.

### [05 · Computer architecture](05)
The memory unit (RAM, screen and keyboard), the CPU and the complete Hack computer, plus an
extended ALU and CPU that execute shift instructions. Brings together all the chips from 01–03
into a computer that runs programs like those of 04. Shows instruction decoding and the
fetch–execute cycle.

## Software

### [06 · Assembler](06)
Translates Hack assembly into binary machine code in two passes, with a symbol table for labels
and variables, including the extended shift instructions. The first stage of the toolchain; its
output runs on the computer from 05. Shows parsing, symbol resolution and writing a translator (Python).

### [07 · VM translator I: stack arithmetic](07)
Translates the stack-based virtual machine language into Hack assembly: arithmetic, overflow-safe
comparisons and the memory segments. The back end of the two-tier compiler, feeding the assembler
from 06. Shows code generation and implementing a stack machine on a register machine (Python).

### [08 · VM translator II: program control](08)
Extends 07 with branching, function calls and returns, and bootstrap code, so that whole
multi-file programs run. Completes the VM layer that the Jack compiler targets. Shows how calling
conventions, stack frames and recursion work at the lowest level (Python).

### [10 · Compiler I: syntax analysis](10)
A tokenizer and recursive-descent parser for the Jack language, which outputs the parse tree as
XML. The front end of the compiler that project 11 completes. Shows lexical analysis, grammars
and recursive-descent parsing (Python).

### [11 · Compiler II: code generation](11)
Completes the Jack compiler with symbol tables and VM code generation for expressions, control
flow, objects, methods, arrays and strings. Its output runs through 08 and 06 on the computer
from 05, closing the loop from a high-level language down to NAND. Shows compiler construction,
scoping and code generation for an object-based language (Python).

Projects 09 (a Jack application) and 12 (the Jack operating system) are not included.

## Running

You need Python 3 and the course's [software suite](https://www.nand2tetris.org/software)
(Hardware Simulator, CPU Emulator, VM Emulator).

- **Chips (01–03, 05):** load a `.tst` file in the Hardware Simulator, e.g. `02/ALU.tst`.
- **Assembly programs (04):** load e.g. `04/mult/Mult.tst` in the CPU Emulator.
- **Assembler:** `python 06/Main.py <file.asm or dir>` writes `.hack` next to the input.
- **VM translator:** `python 08/Main.py <file.vm or dir>` writes `.asm`; a directory `D` becomes
  `D/D.asm`, with bootstrap code if it contains `Sys.vm`. Then run the test's `.tst` in the CPU Emulator.
- **Jack analyzer:** `python 10/JackAnalyzer.py <file.jack or dir>` writes `.xml` over the
  supplied reference files, so `git diff` shows any difference.
- **Jack compiler:** `python 11/JackCompiler.py <file.jack or dir>` writes `.vm` files to run in the VM Emulator.

## License

My code is released under the [MIT License](LICENSE). The test scripts (`.tst` / `.cmp`), sample
programs and file header comments come from the nand2tetris course and the Hebrew University, and
remain under their original [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/) license.
