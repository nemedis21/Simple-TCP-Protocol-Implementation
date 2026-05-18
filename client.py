# student_assignment.py
"""
Student assignment: implement handshake, send data, teardown.
"""

from common import log_event
import socket

LOGFILE = "tcp_log_C.json"


def tcp_handshake(client_sock, seq, ack):
    # 1. Send SYN
    msg = f"SYN,{seq},{ack}"
    client_sock.send(msg.encode())
    log_event(LOGFILE, "Client", "Server", seq, ack, "SYN")

    # 2. Receive SYN-ACK
    data = client_sock.recv(1024).decode()
    parts = data.split(",")

    server_flag = parts[0]
    server_seq = int(parts[1])
    server_ack_to_me = int(parts[2])

    # Log the received SYN-ACK
    log_event(LOGFILE, "Server", "Client", server_seq, server_ack_to_me, server_flag)

    if server_flag == "SYN-ACK":
        # 3. Send ACK
        # Seq increases by 1 bc I sent a SYN
        seq = seq + 1
        # My Ack is Server's Seq + 1
        ack = server_seq + 1

        msg = f"ACK,{seq},{ack}"
        client_sock.send(msg.encode())
        log_event(LOGFILE, "Client", "Server", seq, ack, "ACK")

        print("Handshake Completed")

    return seq, ack


def tcp_send_data(client_sock, seq, ack, data):
    """
    Send application data with DATA flag.
    """
    # 1. Send DATA
    msg = f"DATA,{seq},{ack},{data}"
    client_sock.send(msg.encode())

    # Log sending DATA
    log_event(LOGFILE, "Client", "Server", seq, ack, "DATA")

    # 2. Receive ACK for data
    resp = client_sock.recv(1024).decode()
    parts = resp.split(",") 

    s_flag = parts[0]
    s_seq = int(parts[1])
    s_ack = int(parts[2])

    # Log receiving ACK
    log_event(LOGFILE, "Server", "Client", s_seq, s_ack, s_flag)

    if s_flag == "ACK":
        # Update the Sequence number to match what server expects after (s_ack)
        seq = s_ack
        # Update the Ack number
        ack = s_seq

    return seq, ack


def tcp_teardown(client_sock, seq, ack):
    # 1. Send FIN
    msg = f"FIN,{seq},{ack}"
    client_sock.send(msg.encode())
    log_event(LOGFILE, "Client", "Server", seq, ack, "FIN")

    # 2. Receive ACK 
    data_ack = client_sock.recv(1024).decode()
    parts = data_ack.split(",")
    log_event(LOGFILE, "Server", "Client", int(parts[1]), int(parts[2]), parts[0])

    # 3. Receive FIN
    data_fin = client_sock.recv(1024).decode()
    parts = data_fin.split(",")
    s_seq = int(parts[1])
    s_ack = int(parts[2]) 
    log_event(LOGFILE, "Server", "Client", s_seq, s_ack, parts[0])

    # 4. Send final ACK
    if parts[0] == "FIN":
        # My Seq: I sent FIN previously, so seq increased by 1
        seq = s_ack
        # My Ack: Server sent FIN, so I ack server_seq + 1
        ack = s_seq + 1

        msg = f"ACK,{seq},{ack}"
        client_sock.send(msg.encode())
        log_event(LOGFILE, "Client", "Server", seq, ack, "ACK")
        print("Teardown Completed")


def run_client(host="127.0.0.1", port=9000,
               data=["Hello!", "IMC Server!", "Pleased to visit the server!", "See you next time!"]):
    with open(LOGFILE, "w") as f:
        f.write("")

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((host, port))

    # start num
    seq = 100
    ack = 0

    # 1 handshake
    seq, ack = tcp_handshake(sock, seq, ack)

    # 2 data transfer (stop and wait)
    # Loop through the 'data' argument variable
    for data_item in data:
        seq, ack = tcp_send_data(sock, seq, ack, data_item)

    # 3 teardown
    tcp_teardown(sock, seq, ack)

    sock.close()


if __name__ == "__main__":
    run_client()
