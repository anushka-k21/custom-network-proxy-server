import socket
import threading
import configparser
import sys


BUFFER_SIZE = 4096


def load_config():
    config = configparser.ConfigParser()
    config.read("config/proxy.conf")

    host = config.get("proxy", "host", fallback="0.0.0.0")
    port = config.getint("proxy", "port", fallback=8888)

    return host, port


def handle_client(client_socket, client_address):
    """
    Handle a single client connection.
    For Day 1: just receive and print data.
    """
    print(f"[+] New connection from {client_address}")

    try:
        while True:
            data = client_socket.recv(BUFFER_SIZE)
            if not data:
                break

            print(f"[{client_address}] Received {len(data)} bytes")
            print(data.decode(errors="replace"))

    except Exception as e:
        print(f"[!] Error handling client {client_address}: {e}")

    finally:
        client_socket.close()
        print(f"[-] Connection closed: {client_address}")


def start_proxy():
    host, port = load_config()

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        server_socket.bind((host, port))
        server_socket.listen(50)
        print(f"[*] Proxy listening on {host}:{port}")

    except Exception as e:
        print(f"[!] Failed to bind socket: {e}")
        sys.exit(1)

    try:
        while True:
            client_socket, client_address = server_socket.accept()

            client_thread = threading.Thread(
                target=handle_client,
                args=(client_socket, client_address),
                daemon=True
            )
            client_thread.start()

    except KeyboardInterrupt:
        print("\n[*] Shutting down proxy server")

    finally:
        server_socket.close()


if __name__ == "__main__":
    start_proxy()
