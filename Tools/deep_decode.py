import struct

def decode_nested_tlv(data, base_offset):
    offset = 0
    while offset < len(data) - 3:
        tag = data[offset]
        # Broadcom Nested Tag 格式通常是: [Tag 1B] [Handle 2B] [Len 1B] [Value...]
        # 或者 [Tag 1B] [Len 1B] [Value...]
        
        if tag == 0xD7: # Long Handle Tag
            handle = struct.unpack_from('>H', data, offset + 1)[0]
            length = data[offset + 3]
            value = data[offset + 4 : offset + 4 + length]
            print(f"  [0x{base_offset + offset:04X}] SubTag 0xD7 (Handle 0x{handle:04X}), Len: {length}, Val: {value.hex().upper()}")
            # 如果 Value 里面还有 0x35 (SDP sequence), 继续拆 (可选)
            offset += 4 + length
        elif tag == 0x00:
            offset += 1
        else:
            # 普通 Tag
            length = data[offset + 1]
            value = data[offset + 2 : offset + 2 + length]
            print(f"  [0x{base_offset + offset:04X}] SubTag 0x{tag:02X}, Len: {length}, Val: {value.hex().upper()}")
            offset += 2 + length

def main():
    with open('原始备份数据1.bin', 'rb') as f:
        data = f.read()
    
    # TLV #100 起始于 0x5BEB，跳过前面的 4 字节地址 (A8 A6 20 00) 和 2 字节长度
    # 其实 TLV #100 的结构是: [Tag 0A] [Len 2B] [Addr 4B] [Payload...]
    # 所以 Payload 开始于 0x5BEB + 1 + 2 + 4 = 0x5BF2
    payload_start = 0x5BF2
    payload_end = 0x5F86
    payload = data[payload_start:payload_end]
    
    print(f"--- Decoding Nested Config at 0x{payload_start:X} ---")
    decode_nested_tlv(payload, payload_start)

if __name__ == "__main__":
    main()
