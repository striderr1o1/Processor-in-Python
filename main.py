# under development
from os import sep
import re
MANDATORY = ['HLT', 'LDI', 'LD', 'ST', 'LDX', 'STX', 'MOV',
             'ADD', 'SUB', 'CMP', 'JMP', 'JZ', 'JNZ', 'JN']
PARAMs = [2, 2,2,2,2,2,2,2,2,2,1,1,1,1]
K = 12
ALL = MANDATORY + ['MUL', 'SAR']          
opcodes = {name: (K + i) % 16 for i, name in enumerate(ALL)}

registers = [0] * 8
memory = [0] * 256 
flags = {'Z': 0, 'N': 0}
pc = 0

program_1 = [
        "DATA 128: 087, 048",
        "LD R1, 128",
        "LD R2, 129",
        "ADD R1, R2",
        "ST R1, 200",
        "LD R1, 128",
        "SUB R1, R2",
        "ST R1, 201",
        "HLT"
        ]
program_2 = [
    "DATA 10: 051, 062",
    "LDI R1, 0",
    "LDI R2, 1",
    "LDI R3, 1", # iterator,
    "LDI R4, 8",
    "loop:",
    "ADD R1, R2",
    "ADD R2, R3",
    "CMP R2, R4",
    "JNZ loop",
    "ST R1, 250",
    "HLT"
]

program_3 = [
    "DATA 128: 087 048",
    "LDI R3, 0",
    "LDI R4, 1",
    "increment: ",
        "ADD R3, R4",
    "repeat:",
    "LD R1, 128",
    "LDI R2, 25",
    "CMP R1, R2",
    "JNZ repeat",
    "JZ increment",
    "HLT"
]

#program_3 = [
#    "DATA 128: 087, 048",
#    "LDI R1, 25",
#    "ST R1, 130",
#    "LDI R1, 8",
#    "ST R1, 131",
#    "LDI R1, 135",
#    "ST R1, 132",
#    "LDI R1, 60",
#    "ST R1, 133",
#    "LDI R1, 25",
#    "ST R1, 134",
#    "LDI R1, 7",
#    "ST R1, 135",
#    "HLT"
#]

def assemble(program_lines):
    # pass 1
    labels, words = {}, []
    memory_write_stopping_addr =0
    starting_memory = 0
    instruction_starting_address = 0
    #cleaned_lines = []
    for i in range(0, len(program_lines)):
        line = program_lines[i]
        if "DATA" in line:
            splitted_line = line.split()
            for item in splitted_line:
                if "," in item:
                    split_by_comma = item.split(",")
                    splitted_line.remove(item)
                    splitted_line = splitted_line + split_by_comma
            #print(splitted_line)
            cleaned_lines = ["DATA"]
            for i in range(1, len(splitted_line)):
                cleaned_line = re.sub('\D', '', splitted_line[i])
                cleaned_lines.append(cleaned_line)

            #print(cleaned_lines)
            starting_memory = int(cleaned_lines[1])
            print("starting memory: ", starting_memory)
            counter = 0
            for i in range(2, len(cleaned_lines)-1):
                memory[starting_memory+counter] = cleaned_lines[i]
                counter+=1
            memory_write_stopping_addr = starting_memory+counter # stopping at 130, continue memory write up from 130
            instruction_starting_address = memory_write_stopping_addr
        if ";" in line:
            matching = re.search(r"(.*?);", line)
            program_lines[i] = matching.group(1)
        line = program_lines[i]

        if ":" in line:
            matching = re.search(r"(.*?):", line)
            labels[f"{matching.group(1)}"] = i-1 #instruction number. Subtracting 1 so it stores the address of the next instruction
           # havent removed labels till now 
#    print(program_lines)
    program_lines_labels_removed = []

    for line in program_lines:
        if ":" not in line:
            program_lines_labels_removed.append(line)
    #print(program_lines_labels_removed)

    #end of pass 1
    
    # pass 2
    counter = 0
    instruction_code_sourceline_listing = []
    for line in program_lines_labels_removed:
        seperated_elements_in_instruction = line.split()
        instruction_code_sourceline = {}
        instruction_code_sourceline["instruction"] = line
        #remove commas
        for i in range(0, len(seperated_elements_in_instruction)):
            if "," in seperated_elements_in_instruction[i]:
                seperated_elements_in_instruction[i] = seperated_elements_in_instruction[i].replace(",", "")
        #print(seperated_elements_in_instruction)
        if len(seperated_elements_in_instruction) == 3:
            opcode_portion = seperated_elements_in_instruction[0]
            register_portion = seperated_elements_in_instruction[1][-1]
            value = seperated_elements_in_instruction[2]
            if 'R' in value:
                value = value[-1]
                word = (opcodes[f"{opcode_portion}"] << 12) | (int(register_portion) << 8) | (int(value) << 4) | 0
            else:
                word = (opcodes[f"{opcode_portion}"] << 12) | (int(register_portion) << 8) | int(value)
            #print(f"{word:04X}")
            final_encoding = f"{word:04X}"
            instruction_code_sourceline["code"] = final_encoding
            instruction_code_sourceline["sourceline"] = counter
            final_encoding = {final_encoding: counter}
            words.append(final_encoding)
            instruction_code_sourceline_listing.append(instruction_code_sourceline)

        if len(seperated_elements_in_instruction) == 2:
            opcode_portion = seperated_elements_in_instruction[0]
            if opcodes[f"{opcode_portion}"] == 11:
                register_portion = seperated_elements_in_instruction[1][-1]
                word = (opcodes[f"{opcode_portion}"] << 12) | (int(register_portion) << 8) | (0 << 4) | 0
                final_encoding = f"{word:04X}"
                instruction_code_sourceline["code"] = final_encoding
                instruction_code_sourceline["sourceline"] = counter
                final_encoding = {final_encoding: counter}
            else:
                label = seperated_elements_in_instruction[-1]
                label_location = labels[f"{label}"]
                word = (opcodes[f"{opcode_portion}"] << 12) | (0 << 8) | (0 << 4) | label_location
                final_encoding = f"{word:04X}"
                instruction_code_sourceline["code"] = final_encoding
                instruction_code_sourceline["sourceline"] = counter
                final_encoding = {final_encoding: counter}
            words.append(final_encoding)
            instruction_code_sourceline_listing.append(instruction_code_sourceline)

        if len(seperated_elements_in_instruction) == 1:
            opcode_portion = seperated_elements_in_instruction[0]
            word = (opcodes[f"{opcode_portion}"] << 12) | (0 << 8) | (0 << 4) | 0
            final_encoding = f"{word:04X}"
            instruction_code_sourceline["code"] = final_encoding
            instruction_code_sourceline["sourceline"] = counter
            final_encoding = {final_encoding: counter}
            words.append(final_encoding)
            instruction_code_sourceline_listing.append(instruction_code_sourceline)

        counter+=1

    #writing to memory
    for listing in instruction_code_sourceline_listing:
        memory[memory_write_stopping_addr] = listing["code"] 
        memory_write_stopping_addr+=1
    return labels, instruction_code_sourceline_listing, starting_memory, instruction_starting_address
#word = (opcodes['LDI'] << 12) | (1 << 8) | 7
#print(f'{word:04X}')

def simulator(labels, listing, data_starting_mem, instruction_starting_mem):
    instructions_count = len(listing)
    instruction_pointer = instruction_starting_mem
    hlt = False
    count_of_instructions = 0
    cpi = 0
    cycles = 0
    while(hlt != True):
        hexa_code_str = memory[instruction_pointer]
        opcode = hexa_code_str[0]
        print(listing[instruction_pointer-instruction_starting_mem]["instruction"], " | registers: ", registers, " | Flags: ", flags, " | IP: ", instruction_pointer)
        if opcode == "C":
            #handle_HLT()
            hlt = True
            count_of_instructions+=1
            cycles+=1
            cpi = cycles/count_of_instructions 
            print("CPI: ", cpi)
            break
        if opcode == "D":
            handle_LDI(hexa_code_str)
            cycles+=1
        if opcode == "E":
            handle_LD(hexa_code_str)
            cycles+=2
        if opcode == "F":
            handle_ST(hexa_code_str)
            cycles+=2
        if opcode == "0":
            handle_LDX(hexa_code_str)
            cycles+=2
        if opcode == "1":
            handle_STX(hexa_code_str)
            cycles+=2
        if opcode == "2":
            handle_MOV(hexa_code_str)
            cycles+=1
        if opcode == "3":
            handle_ADD(hexa_code_str)
            cycles+=1
        if opcode == "4":
            handle_SUB(hexa_code_str)
            cycles+=1
        if opcode == "5":
            handle_CMP(hexa_code_str)
            cycles+=1
        if opcode == "6":
            jump_to = handle_JMP(hexa_code_str)
            instruction_pointer = instruction_starting_mem + jump_to - 1
            cycles+=2
        if opcode == "7":
            if flags['Z'] == 1:
                jump_to = handle_JZ(hexa_code_str)
                instruction_pointer = instruction_starting_mem + jump_to -1
                cycles+=2
        if opcode == "8":
            if flags['Z'] == 0:
                jump_to = handle_JNZ(hexa_code_str)
                instruction_pointer = instruction_starting_mem + jump_to -1
                cycles+=2
        if opcode == "9":
            if flags['N'] == 1:
                jump_to = handle_JN(hexa_code_str)
                instruction_pointer = instruction_starting_mem + jump_to -1
                cycles+=2
        if opcode == "A":
            handle_MUL(hexa_code_str)
            cycles+=3
        if opcode == "B":
            handle_self(hexa_code_str)
            cycles+=1
        instruction_pointer+=1
        count_of_instructions+=1
    return

def main():
    labels, listing, data_starting_mem, instruction_starting_mem = assemble(program_2)
    #labels point to the next instruction from where the program should continue
    simulator(labels, listing, data_starting_mem, instruction_starting_mem)
    print("Memory")
    print(memory)


def handle_HLT():
    return

def handle_LDI(hexa_str):
    opcode = hexa_str[0]
    register_number = hexa_str[1]
    instruction = int(hexa_str, 16)
    value = instruction & 0xFF
    registers[int(register_number)] = value
    return

def handle_LD(hexa_str):
    register_number = hexa_str[1]
    instruction = int(hexa_str, 16)
    addr = instruction & 0xFF
    memory_addr = memory[addr]
    if type(memory_addr) is str:
        memory_addr = int(memory_addr)
    registers[int(register_number)] = memory_addr
    return

def handle_ST(hexa_str):
    register_number = hexa_str[1]
    instruction = int(hexa_str, 16)
    address = instruction & 0xFF
    memory[address] = registers[int(register_number)]
    return

def handle_LDX(hexa_str):
    dest_register_number = hexa_str[1]
    src_register_number = hexa_str[2]
    dest_register_number = int(dest_register_number)
    src_register_number = int(src_register_number)
    value_in_src_reg = registers[src_register_number]
    registers[dest_register_number] = memory[value_in_src_reg]
    return

def handle_STX(hexa_str):
    dest_register_number = hexa_str[1]
    src_register_number = hexa_str[2]
    dest_register_number = int(dest_register_number)
    src_register_number = int(src_register_number)
    addr = registers[src_register_number]
    memory[addr] = registers[dest_register_number]
    return

def handle_MOV(hexa_str):
    dest_register_number = hexa_str[1]
    src_register_number = hexa_str[2]
    dest_register_number = int(dest_register_number)
    src_register_number = int(src_register_number)
    registers[dest_register_number] = registers[src_register_number]
    return

def handle_ADD(hexa_str):
    dest_register_number = hexa_str[1]
    src_register_number = hexa_str[2]
    dest_register_number = int(dest_register_number)
    src_register_number = int(src_register_number)
    registers[dest_register_number] = registers[dest_register_number] + registers[src_register_number]
    if registers[dest_register_number] < 0:
        flags["N"] = 1
        flags['Z'] = 0
    if registers[dest_register_number] == 0:
        flags["N"] = 0
        flags['Z'] = 1 
    if registers[dest_register_number] > 0:
        flags["N"] = 0
        flags['Z'] = 0 
    return

def handle_SUB(hexa_str):
    dest_register_number = hexa_str[1]
    src_register_number = hexa_str[2]
    dest_register_number = int(dest_register_number)
    src_register_number = int(src_register_number)
    registers[dest_register_number] = registers[dest_register_number] - registers[src_register_number]
    if registers[dest_register_number] == 0:
        flags['Z'] = 1
        flags["N"] = 0
    if registers[dest_register_number] < 0:
        flags['Z'] = 0 
        flags["N"] = 1
    if registers[dest_register_number] > 0:
        flags['Z'] = 0 
        flags["N"] = 0

    return

def handle_CMP(hexa_str):
    dest_register_number = hexa_str[1]
    src_register_number = hexa_str[2]
    dest_register_number = int(dest_register_number)
    src_register_number = int(src_register_number)
    answer = registers[dest_register_number] - registers[src_register_number]
    if answer == 0:
        flags["N"] = 0
        flags['Z'] = 1
    if answer < 0:
        flags["N"] = 1
        flags['Z'] = 0 
    if answer > 0:
        flags["N"] = 0 
        flags['Z'] = 0 


    return

def handle_JMP(hexa_str):
    #jump_to = int(hexa_str[-1])
    firt_digit = hexa_str[1]
    second_digit = hexa_str[2]
    third_digit = hexa_str[-1]
    combined = firt_digit + second_digit + third_digit
    jump_to = int(combined, 16)
    return jump_to

def handle_JZ(hexa_str):
    firt_digit = hexa_str[1]
    second_digit = hexa_str[2]
    third_digit = hexa_str[-1]
    combined = firt_digit + second_digit + third_digit
    jump_to = int(combined, 16)
    return jump_to

def handle_JNZ(hexa_str):
    firt_digit = hexa_str[1]
    second_digit = hexa_str[2]
    third_digit = hexa_str[-1]
    combined = firt_digit + second_digit + third_digit
    jump_to = int(combined, 16)
    return jump_to

def handle_JN(hexa_str):
    firt_digit = hexa_str[1]
    second_digit = hexa_str[2]
    third_digit = hexa_str[-1]
    combined = firt_digit + second_digit + third_digit
    jump_to = int(combined, 16)
    return jump_to

def handle_MUL(hexa_str):
    dest_register_number = hexa_str[1]
    src_register_number = hexa_str[2]
    dest_register_number = int(dest_register_number)
    src_register_number = int(src_register_number)
    registers[dest_register_number] = registers[dest_register_number] * registers[src_register_number]
    return

def handle_self(hexa_str):
    target_register_number = hexa_str[1]
    target_register_number = int(target_register_number)
    for i in range(0, len(registers)):
        if i != target_register_number:
            registers[target_register_number]+=registers[i]
    return

main()
