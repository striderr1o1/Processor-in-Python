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
            counter = 0
            for i in range(2, len(cleaned_lines)):
                memory[starting_memory+counter] = cleaned_lines[i]
                counter+=1

            #print(memory)

        if ";" in line:
            matching = re.search(r"(.*?);", line)
            program_lines[i] = matching.group(1)
        line = program_lines[i]

        if ":" in line:
            matching = re.search(r"(.*?):", line)
            labels[f"{matching.group(1)}"] = i #instruction number
           # havent removed labels till now 
#    print(program_lines)
    program_lines_labels_removed = []

    for line in program_lines:
        if ":" not in line:
            program_lines_labels_removed.append(line)
    #print(program_lines_labels_removed)
    print(program_lines_labels_removed)

    #end of pass 1
    
    # pass 2
    
    for line in program_lines_labels_removed:
        seperated_elements_in_instruction = line.split()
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
            words.append(final_encoding)

        if len(seperated_elements_in_instruction) == 2:
            opcode_portion = seperated_elements_in_instruction[0]
            label = seperated_elements_in_instruction[-1]
            label_location = labels[f"{label}"]
            print(label_location)
            word = (opcodes[f"{opcode_portion}"] << 12) | (0 << 8) | (0 << 4) | label_location
            final_encoding = f"{word:04X}"
            words.append(final_encoding)

        if len(seperated_elements_in_instruction) == 1:
            opcode_portion = seperated_elements_in_instruction[0]
            word = (opcodes[f"{opcode_portion}"] << 12) | (0 << 8) | (0 << 4) | 0
            final_encoding = f"{word:04X}"
            words.append(final_encoding)

            

    return words, program_lines_labels_removed
#word = (opcodes['LDI'] << 12) | (1 << 8) | 7
#print(f'{word:04X}')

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

words, program_instructions = assemble(program_lines)
#print("---------ASSEMBLY INSTRUCTIONS----------")
for line in program_instructions:
    print(line)

print("---------MACHINE CODE----------")
for word in words:
    print(word)
