from assembler import assemble

program_lines = [
        "DATA 128: 087, 048",
        "LD R1, 128   ; this isfjdfksdfk",
        "LD R2, 129   ; this isfjdfksdfk",
        "LD R1, 155   ; this isfjdfksdfk",
        "loop:",
        "LD R1, 249   ; this isfjdfksdfk",
        "sdfsdf:",
        "JZ loop",
        "MUL R1, 100",
        "HLT"
        ]


labels, listing, data_starting_mem, instruction_starting_mem = assemble(program_lines)
#labels point to the next instruction from where the program should continue
print(labels)
print(listing)
print(data_starting_mem)
print(instruction_starting_mem)
#print(listing)