# This program was modified by Musa Jama / n01709704 
import socket
import argparse
import time
import os
import struct  

def run_client(target_ip, target_port, input_file):
    # 1. Create a UDP socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_address = (target_ip, target_port)
    
    
    sock.settimeout(2.0)

    print(f"[*] Sending file '{input_file}' to {target_ip}:{target_port}")

    if not os.path.exists(input_file):
        print(f"[!] Error: File '{input_file}' not found.")
        return


    seq_num = 0
    CHUNK_SIZE = 1024 

    try:
        with open(input_file, 'rb') as f:
            while True:
                # Read a chunk of the file
                chunk = f.read(CHUNK_SIZE)
                
                if not chunk:
                    
                    break

                
                header = struct.pack('!I', seq_num)
                packet = header + chunk
                
                
                ack_received = False
                retries = 0
                max_retries = 10
                
                while not ack_received and retries < max_retries:
                    try:
                        # Send the packet
                        sock.sendto(packet, server_address)
                        print(f"[*] Sent packet {seq_num} ({len(chunk)} bytes), attempt {retries + 1}")
                        
                        
                        ack_data, addr = sock.recvfrom(1024)
                        
                       
                        if len(ack_data) >= 4:
                            ack_seq = struct.unpack('!I', ack_data[:4])[0]
                            
                            if ack_seq == seq_num:
                                print(f"    [ACK {ack_seq} received]")
                                ack_received = True
                            else:
                                print(f"    [!] Unexpected ACK {ack_seq}, expected {seq_num}")
                                retries += 1
                        else:
                            print(f"    [!] Invalid ACK format")
                            retries += 1
                            
                    except socket.timeout:
                        print(f"    [!] Timeout waiting for ACK {seq_num}, retrying...")
                        retries += 1
                    except Exception as e:
                        print(f"    [!] Error: {e}")
                        retries += 1
                
                if not ack_received:
                    print(f"[!] Failed to send packet {seq_num} after {max_retries} retries")
                    break
                
                
                seq_num += 1

       
        eof_packet = struct.pack('!I', 0xFFFFFFFF) + b''
        sock.sendto(eof_packet, server_address)
        print(f"[*] EOF marker sent. Total packets: {seq_num}")
        print("[*] File transmission complete.")

    except Exception as e:
        print(f"[!] Error: {e}")
    finally:
        sock.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Reliable UDP File Sender")
    parser.add_argument("--target_ip", type=str, default="127.0.0.1", help="Destination IP (Relay or Server)")
    parser.add_argument("--target_port", type=int, default=12000, help="Destination Port")
    parser.add_argument("--file", type=str, required=True, help="Path to file to send")
    args = parser.parse_args()

    run_client(args.target_ip, args.target_port, args.file)