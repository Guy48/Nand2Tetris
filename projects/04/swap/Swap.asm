// This file is part of nand2tetris, as taught in The Hebrew University, and
// was written by Aviv Yaish. It is an extension to the specifications given
// [here](https://www.nand2tetris.org) (Shimon Schocken and Noam Nisan, 2017),
// as allowed by the Creative Common Attribution-NonCommercial-ShareAlike 3.0
// Unported [License](https://creativecommons.org/licenses/by-nc-sa/3.0/).

// The program should swap between the max. and min. elements of an array.
// Assumptions:
// - The array's start address is stored in R14, and R15 contains its length
// - Each array value x is between -16384 < x < 16384
// - The address in R14 is at least >= 2048
// - R14 + R15 <= 16383
//
// Requirements:
// - Changing R14, R15 is not allowed.

// Put your code here.
@R14
D=M
@min
M=D
@max
M=D
@n
M=0

(UPDATEMAX)
    @R14
    D=M
    @n
    D=D+M
    @max
    M=D
    @LOOP
    0;JMP

(UPDATEMIN)
    @R14
    D=M
    @n
    D=D+M
    @min
    M=D
    @LOOP
    0;JMP

(LOOP)
    @n
    D=M
    @R15
    D=D-M
    @SWAP
    D;JEQ
    @R14
    D=M
    @n
    A=D+M
    D=M
    @max
    A=M
    D=D-M
    @UPDATEMAX
    D;JGT
    @R14
    D=M
    @n
    A=D+M
    D=M
    @min
    A=M
    D=D-M
    @UPDATEMIN
    D;JLT
    @n
    M=M+1
    @LOOP
    0;JMP

(SWAP)
    @max
    A=M
    D=M
    @tmp
    M=D

    @min
    A=M
    D=M
    @max
    A=M
    M=D
    @tmp
    D=M
    @min
    A=M
    M=D    
    @END
    0;JMP
    
(END)
    @END
    0;JMP

    


