"""
# PythonMips
Documentation and utility for generating MIPS assembly in Python.

sources:
- [general information, general help](https://www.robertwinkler.com/projects/mips_book/mips_book.pdf)
- [registers, register numbers, instructions](https://www.kth.se/social/files/563c63c9f276547044e8695f/mips-ref-sheet.pdf)
- [syscalls](https://dpetersanderson.github.io/Help/SyscallHelp.html)
- [offset calculation help for arrays](https://github.com/Angus-C-git/DevSheets/blob/master/ASM/MIPS/MIPS_Cheat_Sheet.md#1d-arrays)
- sources for other smaller pieces of information found across various stackoverflow posts, linked within line-comments next to the part requiring extra information
"""

def export_docs(docs: dict, strchar: str = "{strchar}", start: str = "{", beforekey: str = "", afterkey: str = "", pairing: str = ":", sep: str = ",", end: str = "}") -> str:
	"""
	Export a part of this documentation to another programming language. This should account for a majority of the major languages.
	- docs: the documentation-dictionary to re-format
	- strchar: the character that indicates a string
	- start/end: the things that open/close the hash table in the target language
	- beforekey/afterkey: some languages surround the key with brackets for example
	- pairing: the thing that pairs the key and the value. some languages for example use "=" instead of ":"
	- sep: separator between two pairs
	"""

	res: str = start

	for k, v in docs.items():
		res += f"\t{beforekey}{strchar}{k}{strchar}{afterkey}{pairing}{strchar}{v}{strchar}{sep}\n"
	
	res += end

	return res

def _32bits(times: int = 1, plus: int = 0) -> int:
	"""
	MIPS is a 32-bit architecture, so being able to calculate offsets in increments of 32 bits instead of multiplying by 4 makes sense.
	"""
	return times * 4 + plus

def _64bits() -> int:
	return _32bits(2)

def _128bits() -> int:
	return _32bits(4)

def _256bits() -> int:
	return _32bits(8)

def _512bits() -> int:
	return _32bits(16)

def _1024bits() -> int:
	return _32bits(32)

# Register
# MIPS allows two possible names for register 0
use_zero_name: bool = False
zero_names: tuple[str, str] = ("$r0", "$zero")

r: dict[str, str] = {
	# always contains 0. any writes to this register are discarded https://stackoverflow.com/questions/46699358/can-the-mips-register-0-be-used-to-store-and-retrieve-values
	"0": zero_names[use_zero_name],

	"assembler temp": "$at",

	# return values. instructions with return values write them here.
	"rv0": "$v0",
	"rv1": "$v1",

	# arguments. instructions with arguments read them here.
	"arg0": "$a0",
	"arg1": "$a1",
	"arg2": "$a2",
	"arg3": "$a3",

	# temporary registers. as opposed to the saved registers, the documentation does not guarante the state of the temp registers after a return, but this is of course just a convention. see these as your calculation registers.
	"temp0": "$t0",
	"temp1": "$t1",
	"temp2": "$t2",
	"temp3": "$t3",
	"temp4": "$t4",
	"temp5": "$t5",
	"temp6": "$t6",
	"temp7": "$t7",

	# restore the state of these registers whenever you return. see these as your local variables within a certain function-call. save on procedure entry, restore saved state at procedure exit https://stackoverflow.com/questions/20111326/mips-assembly-language-temporary-register-vs-saved-registers
	"saved0": "$s0",
	"saved1": "$s1",
	"saved2": "$s2",
	"saved3": "$s3",
	"saved4": "$s4",
	"saved5": "$s5",
	"saved6": "$s6",
	"saved7": "$s7",

	# another two temp registers. no clue why they split these apart when ordering these.
	"temp8": "$t8",
	"temp9": "$t9",

	# never modify, else things will break
	"kernel1": "$k0",
	"kernel2": "$k1", # this one is to my knowledge only ever written-to once and accessed once (both in the kernel text-segment), you still should never ever write to it though or things will break
	"globalptr": "$gp", # start of global data-segment
	"stackptr": "$sp", # this gives the address of the top of the stack, written to any time "sw", "lw", "sb" or "lb" are used.
	"frameptr": "$fp", #TODO
	"returnaddr": "$ra", # this is written-to with the destination-address whenever $pc reads a jal or jalr instruction

	# the following f registers store floats, and have a similar structure as the ones for integers. these registers use the FPU instead of the CPU, have an f-prefix in front of their number, and have no conventional name. https://stackoverflow.com/questions/14902712/what-number-registers-are-the-floating-point-registers-in-mips

	# the 4 arguments
	"floatrv0": "$f0",
	"floatrv1": "$f1",
	"floatrv2": "$f2",
	"floatrv3": "$f3",

	# first 8 temporary registers
	"floattemp0": "$f4",
	"floattemp1": "$f5",
	"floattemp2": "$f6",
	"floattemp3": "$f7",
	"floattemp4": "$f8",
	"floattemp5": "$f9",
	"floattemp6": "$f10",
	"floattemp7": "$f11", # the table listed at https://stackoverflow.com/questions/54351149/why-are-the-temporary-registers-split-in-the-mips-isa does not contain $f11 AT ALL, though I can only guess this was an accident so I am calling it floattemp7 instead (matching the block of 8 temp integer registers). the table also does not contain $f15 and $f19 either, not sure what the deal with those is

	# arguments
	# the above table says "two arguments" but then includes 3 registers in the range ($f12 to $f14) #TODO
	"floatarg0": "$f12",
	"floatarg1": "$f13",

	# assuming the range above is supposed to be 2 long ($f12 to $f13), this leaves these two unaccounted for. to match the integer register layout, I will include them with the floatargs for now #TODO
	"floatarg2": "$f14",
	"floatarg3": "$f15",

	# 3 or 4 more (unsure) temporary registers
	"floattemp8": "$f16",
	"floattemp9": "$f17",
	"floattemp10": "$f18",
	"floattemp11": "$f19", # this one isn't included in any range according to the table but my best guess is this being a temp-register too, since this forms a block of 4 this way which makes far more sense from a binary counting perspective #TODO

	# 12 saved registers
	"floatsaved0": "$f20",
	"floatsaved1": "$f21",
	"floatsaved2": "$f22",
	"floatsaved3": "$f23",
	"floatsaved4": "$f24",
	"floatsaved5": "$f25",
	"floatsaved6": "$f26",
	"floatsaved7": "$f27",
	"floatsaved8": "$f28",
	"floatsaved9": "$f29",
	"floatsaved10": "$f30",
	"floatsaved11": "$f31",
}
"""
registers
---

Each register also has a number name (for example "$v0" can also be written as "$2"), but the use of this number name is usually deprecated (except perhaps in the case of "$0" for the "$zero" / "$r0" register).
"""

# RegisterNumber
rn: dict[str, int] = {name: num for num, name in enumerate(r.values())}

# SysCall
sc: dict[str, int] = {
	"print int": 1, # $a0 = int to print
	"print float": 2, # $f12 = float to print
	"print double": 3, #$f12 = double to print
	"print string": 4, # $a0 = address of null-terminated string to print

	"read int": 5, # $v0 = int read
	"read float": 6, # $f0 = float read
	"read double": 7, # $f0 = double read
	"read string": 8, # $a0 = address of input buffer, $a1 = maximum number of characters to read

	"allocate heap": 9, # $a0 = number of bytes to allocate. $v0 = address of allocated memory

	"exit": 10, # 

	"print character": 11, # $a0 = character to print
	"read character": 12, # $v0 = character read

	"open file": 13, # $a0 = address of null-terminated string containing filename, $a1 = flags, $a2 = mode. $v0 = fd (negative if error)
	"read from file": 14, # $a0 = file descriptor, $a1 = address of input buffer, $a2 = maximum number of characters to read. $v0 = number of characters read (0 = eof, negative = error).
	"write to file": 15, # $a0 = file descriptor, $a1 = address of output buffer, $a2 = number of characters to write. $v0 = number of characters written (negative = error).
	"close file": 16, # $a0 = file descriptor

	"exit2": 17, # $a0 = termination result

	# all below syscalls are available in MARS, unavailable in SPIM

	"time": 30, # $a0 = low order 32 bits of system time, $a1 = high order 32 bits of system time.

	"MIDI out": 31, # $a0 = pitch (0-127), $a1 = duration in milliseconds, $a2 = instrument (0-127), $a3 = volume (0-127)

	"sleep": 32, # $a0 = the length of time to sleep in milliseconds.

	"sync MIDI out": 33, # $a0 = pitch (0-127), $a1 = duration in milliseconds, $a2 = instrument (0-127), $a3 = volume (0-127)

	"hex print int": 34, # $a0 = int to print
	"bin print int": 35, # $a0 = int to print
	"print uint": 36, # $a0 = int to print

	"set seed": 40, # $a0 = RNG, $a1 = seed
	"rand int": 41, # $a0 = RNG. $a0 = the next next result
	"randrange int": 42, # $a0 = RNG, $a1 = upperbound. $a0 = the next result in the range 0 <= x < upperbound
	"rand float": 43, # $a0 = RNG. $f0 = the next next result
	"rand double": 44, # $a0 = RNG. $f0 = the next next result in the range 0 <= x < 1

	"confirm dialog": 50, # $a0 = address of null-terminated string that is the message to user. $a0 = value of user-chosen option: 0 = Yes, 1 = No, 2 = Cancel
	"input dialog int": 51, # $a0 = address of null-terminated string that is the message to user. $a0 = int read, $a1 = status value: 0 = OK chosen, -1 = input data cannot be correctly parsed, -2 = Cancel chosen, -3 = OK chosen but no data input
	"input dialog float": 52, # $a0 = address of null-terminated string that is the message to user. $a0 = float read, $a1 = status value: 0 = OK chosen, -1 = input data cannot be correctly parsed, -2 = Cancel chosen, -3 = OK chosen but no data input
	"input dialog double": 53, # $a0 = address of null-terminated string that is the message to user. $a0 = double read, $a1 = status value: 0 = OK chosen, -1 = input data cannot be correctly parsed, -2 = Cancel chosen, -3 = OK chosen but no data input
	"input dialog str": 54, # $a0 = address of null-terminated string that is the message to user. $a0 = str read, $a1 = status value: 0 = OK chosen, -1 = input data cannot be correctly parsed, -2 = Cancel chosen, -3 = OK chosen but no data input

	"message dialog": 55, # $a0 = address of null-terminated string, $a1 = the type of message to be displayed: 0 = error message indicated by Error icon, 1 = information message indicated by Information icon, 2 = warning message indicated by Warning icon, 3 = question message indicated by Question icon, other = plain message (no icon displayed)
	"message dialog int": 56, # $a0 = address of null-terminated string to display, $a1 = int to display in string form after the first string
	"message dialog float": 57, # $a0 = address of null-terminated string to display, $f12 = float to display in string form after the first string
	"message dialog double": 58, # $a0 = address of null-terminated string to display, $f12 = double to display in string form after the first string
	"message dialog string": 59, # $a0 = address of null-terminated string to display, $a1 = address of null-terminated string to display after the first string
}
"""
system calls
---
```python
keys = ['print int', 'print float', 'print double', 'print string', 'read int', 'read float', 'read double', 'read string', 'allocate heap', 'exit', 'print character', 'read character', 'open file', 'read from file', 'write to file', 'close file', 'exit2', 'time', 'MIDI out', 'sleep', 'sync MIDI out', 'hex print int', 'bin print int', 'print uint', 'set seed', 'rand int', 'randrange int', 'rand float', 'rand double', 'confirm dialog', 'input dialog int', 'input dialog float', 'input dialog double', 'input dialog str', 'message dialog', 'message dialog int', 'message dialog float', 'message dialog double', 'message dialog string']
```
"""

# Instruction
i: dict[str, str] = {
	"add": "add", # r1 = r2 + r3;
	"add immediate": "addi", # r1 = r2 + i;
	"add immediate unsigned": "addiu", # r1 = r2 + i;
	"add unsigned": "addu", # r1 = r2 + r3;
	"and": "and", # r1 = r2 & r3;
	"and immediate": "andi", # r1 = r2 & i;
	"branch if equal": "beq", # if(r1 == r2){$pc = BTA;} else{nop;}
	"branch if not equal": "bne", # if(r1 != r2){$pc = BTA;} else{nop;}
	"jump and link register": "jalr", # $ra = $pc + 4; $pc = r1;
	"jump register": "jr", # $pc = r1;
	"jump": "j", # $pc = JTA;
	"jump to address label": "jal", # $ra = $pc + 4; $pc = JTA;
	"load byte": "lb", # r1 = signext(mem[r2 + signext(i)]{7:0});
	"load byte unsigned": "lbu", # r1 = zeroext(mem[r2 + signext(i)]{7:0});
	"load upper immediate": "lui", # r1 = concat(i, $0{15:0});
	"load word": "lw", # r1 = mem[r2 + signext(i)]);
	"multiply": "mul", # r1 = r2 * r3;
	"not or": "nor", # r1 = !(r2 | r3);
	"or immediate": "ori", # r1 = r2 | zeroext(i);
	"set if less than": "slt", # r1 = r1 < r2;
	"set if less than unsigned": "sltu", # r1 = r1 < r2;
	"set if less than immediate": "slti", # r1 = r1 < i;
	"set if less than immediate unsigned": "sltiu", # r1 = r1 < i;
	"shift left logical": "sll", # r1 = r2 << shamt;
	"shift left logical variable": "sllv", # r1 = r2 << r3{4:0};
	"shift right arithmetic": "sra", # r1 = r2 >> shamt;
	"shift right logical": "srl", # r1 = r2 >> shamt;
	"shift right logical variable": "srlv", # # r1 = r2 >> r3{4:0};
	"store byte": "sb", # mem[r1 + signext(i)]{7:0} = r2;
	"store word": "sw", # mem[r1 + signext(i)] = r2;
	"subtract": "sub", # r1 = r2 - r3;
	"subtract unsigned": "subu", # r1 = r2 - r3;
	"xor": "xor", # r1 = r2 ^ r3;
	"xor immediate": "xori", # r1 = r2 ^ i;

	# the following are pseudo-instructions, being a shorthand for one or two lines of MIPS. they behave exactly like regular instructions, and are therefore not being separated into a separate dict.
	"load address": "la",
	"load immediate": "li",
	"branch if less or equal":"ble",
	"move":"move",
	"no operation":"nop",
}
"""
instructions
---
```python
keys = ['add', 'add immediate', 'add immediate unsigned', 'add unsigned', 'and', 'and immediate', 'branch if equal', 'branch if not equal', 'jump and link register', 'jump register', 'jump', 'jump to address label', 'load byte', 'load byte unsigned', 'load upper immediate', 'load word', 'multiply', 'not or', 'or immediate', 'set if less than', 'set if less than unsigned', 'set if less than immediate', 'set if less than immediate unsigned', 'shift left logical', 'shift left logical variable', 'shift right arithmetic', 'shift right logical', 'shift right logical variable', 'store byte', 'store word', 'subtract', 'subtract unsigned', 'xor', 'xor immediate', 'load address', 'load immediate', 'branch if less or equal', 'move', 'no operation']
```

prefix 0b before a binary number refers to howevermany bits follow

all numbers not representing bits are base 10

a pair of curly braces refers to bit-slicing. "X{8:2}" would for instance mean that bits 8 to 2 were sliced out. Slices are notated in this direction because MIPS is little-endian.

concat(x, y, ...) concatenates sequences of bits in the order given by the arguments

zeroext(x) returns a 32-bit value, where zero are added as padding to the most significant side of x.

signext(x) returns a 32-bit sign extended value of x in two's complement form.

Jump to target address:
JTA = concat(
	(PC + 4){31:28} address(label), 0b00
)

Branch target address:
BTA = PC + 4 + signext(imm) * 4

"shamt" is an abbreviation for "shift amount", i.e. how many bits that 
should be shifted.

r"r[1-3]" refers to the register given, in the argument order given to the instruction
"i" refers to an immediate value
"""

# Directive
d: set[str] = {
	".data", # data section
	".ascii", # const ascii string
	".align", # word alignment
	".word", # const word
	".byte", # const byte
	".global", # global declaration
	".space", # allocate X amount of space
	".text", # code section
}
"""
directives
---
```python
keys = d: set[str] = {
	".data", # data section
	".ascii", # const ascii string
	".align", # word alignment
	".word", # const word
	".byte", # const byte
	".global", # global declaration
	".space", # allocate X amount of space
	".text", # code section
}
```
"""
