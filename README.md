# Custom Processor Design, Assembler and Simulation Tool

A 16-bit processor designed for the Computer Architecture Lab (CSL-327), with an assembler that turns assembly into machine code and a simulator that runs that machine code.

The processor is a software model. Registers, memory, flags, and the opcode table are Python lists and dictionaries. The simulator fetches each instruction from memory, decodes the opcode, and executes it.

## Group parameters

| Parameter | Value |
| --- | --- |
| `a` | 087 |
| `b` | 048 |
| `S` | 5 |
| `T = a + b + S` | 140 |
| Opcode key `K = T mod 16` | 12 (`C`) |
| Assigned extra instruction | `MUL` |
| Self-designed instruction | `SAR` |
| Loop count `N = 5 + (a mod 6)` | 8 |
| Memory cost `M = 2 + (b mod 3)` | 2 |

## Processor

- Word size: 16 bits. Each instruction is one word, written as four hex digits.
- Registers: `R0` to `R7`.
- Memory: 256 locations. The program is placed after any `DATA` values. Data for the lab programs starts at address 128.
- Flags: `Z` is set when a result is zero. `N` is set when a result is negative.
- `DATA address: v1, v2, ...` writes values into memory before the program runs. It is an assembler directive, so it uses no cycles.

## Instruction formats

| Format | Digit 1 | Digit 2 | Digits 3 and 4 | Instructions |
| --- | --- | --- | --- | --- |
| Register | opcode | `rd` | `rs`, then `0` | `LDX`, `STX`, `MOV`, `ADD`, `SUB`, `CMP`, `MUL` |
| Immediate | opcode | `rd` | 8-bit value or address | `LDI`, `LD`, `ST` |
| Jump | opcode | `0` | target | `JMP`, `JZ`, `JNZ`, `JN` |
| None | opcode | `0` | `00` | `HLT` |

## Opcode table

`HLT` gets opcode `K = 12`. Each later instruction gets the next opcode, wrapping from `F` back to `0`.

| Instruction | Opcode | Meaning | Flags |
| --- | --- | --- | --- |
| `HLT` | `C` | Stop the program | — |
| `LDI rd, value` | `D` | `rd = value` | — |
| `LD rd, address` | `E` | `rd = memory[address]` | — |
| `ST rd, address` | `F` | `memory[address] = rd` | — |
| `LDX rd, rs` | `0` | `rd = memory[rs]` | — |
| `STX rd, rs` | `1` | `memory[rs] = rd` | — |
| `MOV rd, rs` | `2` | `rd = rs` | — |
| `ADD rd, rs` | `3` | `rd = rd + rs` | `Z`, `N` |
| `SUB rd, rs` | `4` | `rd = rd - rs` | `Z`, `N` |
| `CMP rd, rs` | `5` | Compare `rd - rs` and keep only the flags | `Z`, `N` |
| `JMP address` | `6` | Jump to the target | — |
| `JZ address` | `7` | Jump if `Z = 1` | — |
| `JNZ address` | `8` | Jump if `Z = 0` | — |
| `JN address` | `9` | Jump if `N = 1` | — |
| `MUL rd, rs` | `A` | `rd = rd * rs` | — |
| `SAR rd` | `B` | Add every other register into `rd` | — |

`LD` copies a value from memory into a register. `ST` copies a value from a register into memory. `LDI` writes a constant that is stored in the instruction itself.

## Assembler

`assemble` uses two passes.

Pass 1 reads `DATA`, records labels, and strips comments that start with `;`.

Pass 2 encodes each instruction as a 16-bit word and writes the words into memory.

## Simulator

`simulator` starts at the first instruction in memory and repeats until `HLT`:

1. Fetch the word at the instruction pointer.
2. Decode the first hex digit as the opcode.
3. Execute the matching handler and update registers, memory, and flags.
4. Add the instruction's cycle cost.

Each step prints the instruction, registers, flags, and instruction pointer. After `HLT`, the simulator prints CPI and the memory contents.

### Cycle costs

A cycle is one tick of the processor clock. `cycles` is the total number of ticks used by the run.

| Instruction | Cycles |
| --- | --- |
| `LD`, `ST`, `LDX`, `STX` | 2 |
| A jump that is taken | 2 |
| `MUL` | 3 |
| Everything else, including a jump that is not taken | 1 |

`CPI = total cycles / instructions executed`. The count includes every instruction that ran, including each pass through a loop and `HLT`.

## Programs

`main` currently assembles and runs `program_2`. Change that call to `program_1` or `program_3` to run another program.

**Program 1.** Place `087` and `048` at addresses 128 and 129. Store `a + b` at address 200 and `a - b` at address 201.

**Program 2.** Option `(T mod 5) = 0`: sum of the numbers 1 to `N`, with `N = 8`. The answer is stored at address 250. The sum of 1 to 8 is 36.

**Program 3.** Option `((T + b) mod 5) = 3`: count how many elements of the array equal 25, and store that count at address 251. The array at address 128 is:

```text
DATA 128: 087, 048, 25, 8, 135, 60, 25, 7
```

That is `a`, `b`, `25`, `N`, `a + b`, `60`, `25`, `7`. Two elements equal 25.

## Current status

`program_1` matches the required sum and difference.

`program_2` runs and stores `28` at address 250. The loop stops when `R2` reaches `8`, so `8` itself is never added. The sum of 1 to 8 is `36`.

`program_3` in `main.py` is not finished. It does not yet load the full eight-element array or count the values equal to 25.

A jump that is not taken currently adds 0 cycles. The cycle table above uses the lab cost of 1.

## Run

Python 3 is enough. From the project folder:

```bash
python main.py
```

## Files

| File | Contents |
| --- | --- |
| `main.py` | Processor model, assembler, simulator, and the three programs |
| `file.md` | Opcode table |
| `README.md` | This description |
