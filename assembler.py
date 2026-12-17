# under development
from os import sep
import re
MANDATORY = ['HLT', 'LDI', 'LD', 'ST', 'LDX', 'STX', 'MOV',
             'ADD', 'SUB', 'CMP', 'JMP', 'JZ', 'JNZ', 'JN']
PARAMs = [2, 2,2,2,2,2,2,2,2,2,1,1,1,1]
K = 12
ALL = MANDATORY + ['MUL', '']          
opcodes = {name: (K + i) % 16 for i, name in enumerate(ALL)}

registers = [0] * 8
memory = [0] * 256 
flags = {'Z': 0, 'N': 0}
pc = 0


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
    print(memory)
    return labels, instruction_code_sourceline_listing, starting_memory, instruction_starting_address
#word = (opcodes['LDI'] << 12) | (1 << 8) | 7
#print(f'{word:04X}')



