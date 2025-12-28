import socket
from dnslib import DNSRecord, DNSHeader, RR, A, QTYPE
import time
import sys

# Configuration
DNS_PORT = 53

def get_hotspot_ip():
    try:
        hostname = socket.gethostname()
        ips = socket.gethostbyname_ex(hostname)[2]
        # Prefer standard Windows Hotspot IP
        for ip in ips:
            if ip.startswith("192.168.137."):
                return ip
        # Fallback to any 192.168
        for ip in ips:
            if ip.startswith("192.168."):
                return ip
        # Fallback to whatever
        return socket.gethostbyname(hostname)
    except:
        return '127.0.0.1'

LOCAL_IP = get_hotspot_ip()

def start_dns_server():
    print(f"[*] Starting DNS Server on port {DNS_PORT}")
    try:
         hostname = socket.gethostname()
         ips = socket.gethostbyname_ex(hostname)[2]
         print(f"[*] Available IPs: {ips}")
         print(f"[*] Advertising IP: {LOCAL_IP}")
    except:
         print(f"[*] Advertising IP: {LOCAL_IP}")
    print("[*] Intercepting all traffic...")
    
    # Create UDP socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.bind(('0.0.0.0', DNS_PORT))
    except PermissionError:
        print("[!] Error: Permission denied. Run as Administrator.")
        sys.exit(1)
    except OSError as e:
        print(f"[!] Error binding to port 53: {e}")
        print("[!] Ensure no other DNS service (like ICS) is running.")
        sys.exit(1)

    while True:
        data, addr = sock.recvfrom(512)
        try:
            request = DNSRecord.parse(data)
            qname = request.q.qname
            qtype = QTYPE[request.q.qtype]
            
            # Create Reply
            reply = DNSRecord(DNSHeader(id=request.header.id, qr=1, aa=1, ra=1), q=request.q)
            
            # Resolve EVERYTHING to Local IP (A Records)
            if request.q.qtype == QTYPE.A:
                reply.add_answer(RR(qname, QTYPE.A, rdata=A(LOCAL_IP), ttl=60))
                print(f"[+] Redirecting {qname} -> {LOCAL_IP}")
            
            sock.sendto(reply.pack(), addr)
        except Exception as e:
            print(f"[!] Error processing request: {e}")

if __name__ == '__main__':
    start_dns_server()
