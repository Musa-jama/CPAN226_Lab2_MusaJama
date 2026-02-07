# This program was modified by Musa Jama / n01709704 

import socket
import argparse
import struct  
import os      

def run_server(port, output_file):
    # 1. Create a UDP socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    # 2. Bind the socket to the port (0.0.0.0 means all interfaces)
    server_address = ('', port)
    print(f"[*] Server listening on port {port}")
    sock.bind(server_address)

    
    expected_seq_num = 0
    buffer = {}
    
 
    current_output = output_file

    try:
        
        f = open(current_output, 'wb')
        print(f"[*] Ready to receive. Saving to: {current_output}")
        
        while True:
            data, addr = sock.recvfrom(4096)
            
            
            if len(data) < 4:
                print(f"[!] Received invalid packet (too small: {len(data)} bytes)")
                continue
            
            seq_num = struct.unpack('!I', data[:4])[0]
            payload = data[4:]
            
            
            if seq_num == 0xFFFFFFFF:
                print(f"[*] EOF marker received from {addr}")
                break
            
            print(f"[*] Received packet {seq_num} ({len(payload)} bytes) from {addr}")
            
            
            ack_packet = struct.pack('!I', seq_num)
            sock.sendto(ack_packet, addr)
            print(f"    [Sent ACK {seq_num}]")
            
            
            if seq_num == expected_seq_num:
               
                f.write(payload)
                print(f"    [Wrote packet {seq_num} to file]")
                expected_seq_num += 1
                
               
                while expected_seq_num in buffer:
                    buffered_data = buffer.pop(expected_seq_num)
                    f.write(buffered_data)
                    print(f"    [Flushed buffered packet {expected_seq_num} to file]")
                    expected_seq_num += 1
                    
            elif seq_num > expected_seq_num:
                
                buffer[seq_num] = payload
                print(f"    [Buffered out-of-order packet {seq_num} (expected {expected_seq_num})]")
                
            else:
                
                print(f"    [Ignored duplicate packet {seq_num}]")
        
        # Close file
        f.close()
        print(f"[*] File saved to: {current_output}")
        
        
        file_size = os.path.getsize(current_output) if os.path.exists(current_output) else 0
        print(f"[*] File size: {file_size} bytes")
        print(f"[*] Total packets received in order: {expected_seq_num}")
        if buffer:
            print(f"[!] Unprocessed packets in buffer: {list(buffer.keys())}")
        
        print("==== Reception complete ====")

    except KeyboardInterrupt:
        print("\n[!] Server stopped manually.")
    except Exception as e:
        print(f"[!] Error: {e}")
    finally:
        sock.close()
        print("[*] Server socket closed.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Reliable UDP File Receiver")
    parser.add_argument("--port", type=int, default=12001, help="Port to listen on")
    parser.add_argument("--output", type=str, default="received_file.jpg", help="File path to save data")
    args = parser.parse_args()

    try:
        run_server(args.port, args.output)
    except KeyboardInterrupt:
        print("\n[!] Server stopped manually.")
    except Exception as e:
        print(f"[!] Error: {e}")