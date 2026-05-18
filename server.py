# server.py
"""
TCP server for student assignment, with handshake, data transfer, teardown.
"""

import socket
from common import log_event

LOGFILE = "tcp_log_S.json"


def run_server(host="127.0.0.1", port=9000):
    # Clear old log
    with open(LOGFILE, "w") as f:
        f.write("")

    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_sock.bind((host, port))
    server_sock.listen(1)
    print(f"Server listening on {host}:{port}")

    conn, addr = server_sock.accept()
    print(f"Connected by {addr}")

    # Server's starting Sequence Number
    seq_server = 500

    while True:
        try:
            data = conn.recv(2048).decode()
            if not data:
                break


            # Format: FLAG,SEQ,ACK,DATA
            parts = data.split(",", 3)
            flag = parts[0]
            seq_client = int(parts[1])
            ack_client = int(parts[2])
            payload = parts[3] if len(parts) > 3 else ""

            # Log what the Server received
            log_event(LOGFILE, "Client", "Server", seq_client, ack_client, flag)

            # ---------------------------
            #   HANDSHAKE
            # ---------------------------
            if flag == "SYN":
                print("[Server] Received SYN")
                # SYN-ACK Logic:
                # Ack = Client_Seq + 1
                ack_to_client = seq_client + 1

                # Send SYN-ACK
                msg = f"SYN-ACK,{seq_server},{ack_to_client}"
                conn.send(msg.encode())

                # Log sending SYN-ACK
                log_event(LOGFILE, "Server", "Client", seq_server, ack_to_client, "SYN-ACK")

                # Server sequence increases by 1 after SYN
                seq_server += 1

            elif flag == "ACK":
                # Used in Handshake final step and Teardown
                print("[Server] Received ACK")
                continue

            # ---------------------------
            #   DATA Receive
            # ---------------------------
            elif flag == "DATA":
                print(f"[Server] Received DATA: {payload}")

                # Calculate Length of data for ACK
                data_len = len(payload)
                ack_to_client = seq_client + data_len

                # Send ACK
                msg = f"ACK,{seq_server},{ack_to_client}"
                conn.send(msg.encode())

                # Log sending ACK
                log_event(LOGFILE, "Server", "Client", seq_server, ack_to_client, "ACK")

            # ---------------------------
            #   TEARDOWN
            # ---------------------------
            elif flag == "FIN":
                print("[Server] Received FIN")

                # 1. Send ACK for the Client's FIN
                ack_to_client = seq_client + 1
                msg_ack = f"ACK,{seq_server},{ack_to_client}"
                conn.send(msg_ack.encode())
                log_event(LOGFILE, "Server", "Client", seq_server, ack_to_client, "ACK")

                # 2. Send Server's own FIN
                msg_fin = f"FIN,{seq_server},{ack_to_client}"
                conn.send(msg_fin.encode())
                log_event(LOGFILE, "Server", "Client", seq_server, ack_to_client, "FIN")


            else:
                continue
        except Exception as e:
            print(f"Error: {e}")
            break

    conn.close()
    server_sock.close()
    print("Server closed.")


if __name__ == "__main__":
    run_server()
