# nand2tetris

My implementation of the [nand2tetris](https://www.nand2tetris.org) course, as taught at the
Hebrew University of Jerusalem. It builds a working computer from NAND gates up, then the
toolchain that compiles a high-level language (Jack) down to that computer's machine code.

| Project | Contents | Language |
|---|---|---|
| [01](projects/01) | Boolean logic: Not, And, Or, Xor, Mux, DMux and their 16-bit / multi-way versions, built from Nand | HDL |
| [02](projects/02) | Boolean arithmetic: adders, incrementer, ALU, plus `ShiftLeft` / `ShiftRight` | HDL |
| [03](projects/03) | Sequential logic: Bit, Register, RAM8 up to RAM16K, program counter | HDL |
| [04](projects/04) | Machine language: multiplication, keyboard-driven screen fill, swapping an array's min and max | Hack assembly |
| [05](projects/05) | Computer architecture: Memory, CPU, Computer, plus an extended ALU / CPU with shift instructions | HDL |
| [06](projects/06) | Assembler: Hack assembly to binary (two passes, symbol table) | Python |
| [07](projects/07) | VM translator I: stack arithmetic and memory segments to Hack assembly | Python |
| [08](projects/08) | VM translator II: program flow, function call / return, bootstrap code | Python |
| [10](projects/10) | Jack syntax analyzer: tokenizer and recursive-descent parser, output as an XML parse tree | Python |
| [11](projects/11) | Jack compiler: symbol table and code generation to VM code | Python |

Projects 09 (a Jack application) and 12 (the Jack operating system) are not included.

The Hebrew University version adds shift operations at every layer: `ShiftLeft` / `ShiftRight`
chips, CPU instructions such as `M=M<<` and `D=D>>`, the VM commands `shiftleft` / `shiftright`,
and the Jack unary operators `^` (shift left) and `#` (shift right).

## Running

You need Python 3 and the course's [software suite](https://www.nand2tetris.org/software)
(Hardware Simulator, CPU Emulator, VM Emulator).

- **Chips (01–03, 05):** load a `.tst` file in the Hardware Simulator, e.g. `projects/02/ALU.tst`.
- **Assembly programs (04):** load e.g. `projects/04/mult/Mult.tst` in the CPU Emulator.
- **Assembler:** `python projects/06/Main.py <file.asm or dir>` writes `.hack` next to the input.
- **VM translator:** `python projects/08/Main.py <file.vm or dir>` writes `.asm`; a directory `D`
  becomes `D/D.asm`, with bootstrap code if it contains `Sys.vm`. Then run the test's `.tst` in the CPU Emulator.
- **Jack analyzer:** `python projects/10/JackAnalyzer.py <file.jack or dir>` writes `.xml` over the
  supplied reference files, so `git diff` shows any difference.
- **Jack compiler:** `python projects/11/JackCompiler.py <file.jack or dir>` writes `.vm` files to run in the VM Emulator.

## License

My code is released under the [MIT License](LICENSE). The test scripts (`.tst` / `.cmp`), sample
programs and file header comments come from the nand2tetris course and the Hebrew University, and
remain under their original [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/) license.
