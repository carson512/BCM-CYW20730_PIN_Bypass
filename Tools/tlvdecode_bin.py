import struct
import os
import sys

def decode_tlv(filepath, start_offset=0x02C0):
    if not os.path.exists(filepath):
        print(f"Error: File {filepath} not found.")
        return

    with open(filepath, 'rb') as f:
        data = f.read()

    print(f"Decoding TLVs from {filepath} starting at 0x{start_offset:X}...\n")
    
    offset = start_offset
    tlv_count = 1
    
    # 动态区 DS 的结束通常由特定的 Tag 或全 00/FF 决定。
    # 我们解析直到文件末尾或遇到明显的无效数据。
    
    while offset < len(data):
        # 检查是否还有足够的数据读取 Tag (1 byte) 和 Length (1 or 2 bytes?)
        # Broadcom CGS 的 Length 比较特殊：
        # - 静态区 (SS) 是 1 byte Tag + 1 byte Len.
        # - 动态区 (DS) 有时是 1 byte Tag + 1 byte Len，有时是 2 bytes Len?
        # 根据您提供的 GitHub 示例:
        # Tag 105 (0x69), Len 2. Value 0. (Offset 2C0 -> 2C5? 5 bytes total?)
        # 2C0 (Tag) + ? (Len) + 2 (Val) = 5? 
        # Tag (1) + Len (2) + Val (2) = 5.
        # 这意味着 DS 区的 Length 可能是 2 字节 (Little Endian)！
        
        # 让我们先尝试读取 Tag
        tag = data[offset]
        
        # 检查结束条件
        if tag == 0x00 and offset + 4 < len(data) and data[offset+1] == 0x00:
             # 可能是 Padding 或结束
             # 看看后面是不是全是 0
             if all(b == 0 for b in data[offset:offset+16]):
                 print(f"End of Data detected at 0x{offset:X}")
                 break
        
        # 尝试解析 Length (假设是 2 字节，根据示例)
        # 示例: TLV #1 [2C0 - 2C5] (Length=5 bytes)
        # Tag(1) + Len(2) + Value(2) = 5. Correct.
        
        if offset + 3 > len(data): break
        
        length = struct.unpack_from('<H', data, offset + 1)[0]
        
        # Value Start
        val_start = offset + 3
        val_end = val_start + length
        
        if val_end > len(data):
            print(f"Error: TLV length overflow at 0x{offset:X}")
            break
            
        value = data[val_start:val_end]
        
        print(f"TLV #{tlv_count} [0x{offset:X} - 0x{val_end:X}]:")
        print(f"  Type: {tag} (0x{tag:02X})")
        print(f"  Length: {length}")
        print(f"  Value: {value.hex()}")
        print("-" * 50)
        
        offset = val_end
        tlv_count += 1

if __name__ == "__main__":
    # 使用原始备份数据
    decode_tlv('原始备份数据1.bin', 0x02C0)
