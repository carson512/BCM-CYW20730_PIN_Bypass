import struct
import os

def patch_firmware():
    # 使用最新的可用基础版本
    input_file = 'modified_clean_tweak.bin'
    if not os.path.exists(input_file):
        input_file = '原始备份数据1.bin'
        
    output_file = 'modified_patch_code.bin'
    
    with open(input_file, 'rb') as f:
        data = bytearray(f.read())
        
    # 特征码定位：
    # 我们寻找 Image 3 中的指令序列
    # UDIV.W R2, R1, R0  (32-bit Thumb2)
    # MLS.W  R0, R0, R2, R1 (32-bit Thumb2)
    # UXTH   R2, R0      (16-bit Thumb) -> 82 B2
    # STRH   R2, [R4, #0x38] (16-bit Thumb) -> 22 87 (Offset 0x38 = 56. 56/2 = 28. 5-bit imm = 11100. Opcode 8000. 1000 0111 0010 0010 -> 8722 -> 2287)
    
    # 机器码 (Hex) 推算:
    # UDIV R2, R1, R0: FB B1 F2 F0
    # MLS  R0, R0, R2, R1: FB 00 10 12
    # UXTH R2, R0: B2 82
    # STRH R2, [R4, #0x38]: 22 87
    
    # 我们搜索这串 Hex。注意 Little Endian。
    # B1 FB F0 F2 (UDIV)
    # 00 FB 12 10 (MLS)
    # 82 B2       (UXTH)
    # 22 87       (STRH)
    
    pattern = bytes.fromhex("B1FBF0F200FB121082B22287")
    replace_code = bytes.fromhex("0022") # MOVS R2, #0
    
    print(f"Searching for pattern: {pattern.hex().upper()}")
    
    offset = data.find(pattern)
    
    if offset != -1:
        print(f"FOUND Pattern at Offset: 0x{offset:X}")
        
        # 补丁位置：pattern 偏移 + 8 字节 (跳过 UDIV 和 MLS)
        # UDIV(4) + MLS(4) = 8
        patch_offset = offset + 8
        
        # 验证原来的指令是 UXTH (82 B2)
        original_bytes = data[patch_offset:patch_offset+2]
        print(f"Original bytes at patch loc: {original_bytes.hex().upper()}")
        
        if original_bytes == bytes.fromhex("82B2"):
            # 应用补丁: MOVS R2, #0 (00 22)
            data[patch_offset] = 0x00
            data[patch_offset+1] = 0x22
            print("PATCH APPLIED: Changed UXTH R2, R0 -> MOVS R2, #0")
            
            with open(output_file, 'wb') as out_f:
                out_f.write(data)
            print(f"Created '{output_file}' successfully.")
        else:
            print("Safety check failed: Bytes at patch location do not match UXTH.")
    else:
        print("Pattern not found. Trying a shorter pattern...")
        # 尝试短一点的 pattern (只匹配 MLS 后半部分 + UXTH + STRH)
        # MLS: 00 FB 12 10
        pattern_short = bytes.fromhex("00FB121082B22287")
        offset = data.find(pattern_short)
        if offset != -1:
            print(f"FOUND Short Pattern at Offset: 0x{offset:X}")
            patch_offset = offset + 4
            data[patch_offset] = 0x00
            data[patch_offset+1] = 0x22
            print("PATCH APPLIED (Short).")
            with open(output_file, 'wb') as out_f:
                out_f.write(data)
        else:
            print("ERROR: Code pattern not found. Firmware might vary slightly.")

if __name__ == "__main__":
    patch_firmware()
