import socket
import threading

HOST = "0.0.0.0"
PORT = 5001

clients = {}
clients_lock = threading.Lock()


def broadcast(message, exclude_socket=None):
    dead_clients = []

    with clients_lock:
        for client_socket in list(clients.keys()):
            if client_socket == exclude_socket:
                continue

            try:
                client_socket.sendall(message.encode("utf-8"))
            except Exception:
                dead_clients.append(client_socket)

    for dead_client in dead_clients:
        remove_client(dead_client)


def remove_client(client_socket):
    screen_name = None

    with clients_lock:
        if client_socket in clients:
            screen_name = clients[client_socket]
            del clients[client_socket]

    try:
        client_socket.close()
    except Exception:
        pass

    if screen_name:
        print(f"{screen_name} disconnected")

        broadcast(
            f"SYSTEM|✨ {screen_name} has left the room!"
        )


def handle_client(client_socket, address):
    screen_name = None

    try:
        screen_name = client_socket.recv(1024).decode("utf-8").strip()

        if not screen_name:
            client_socket.close()
            return

        with clients_lock:
            clients[client_socket] = screen_name

        print(f"{screen_name} connected from {address}")

        broadcast(
            f"SYSTEM|✨ {screen_name} has joined the room!"
        )

        while True:
            data = client_socket.recv(4096)

            if not data:
                break

            message = data.decode("utf-8").strip()

            if not message:
                continue

            broadcast(
                f"CHAT|{screen_name}|{message}",
                exclude_socket=None
            )

    except ConnectionResetError:
        pass

    except Exception as e:
        print(f"Client error: {e}")

    finally:
        remove_client(client_socket)


def main():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    server_socket.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_REUSEADDR,
        1
    )

    server_socket.bind((HOST, PORT))
    server_socket.listen()

    print(f"Server listening on {HOST}:{PORT}")

    try:
        while True:
            client_socket, address = server_socket.accept()

            thread = threading.Thread(
                target=handle_client,
                args=(client_socket, address),
                daemon=True
            )
            thread.start()

    except KeyboardInterrupt:
        print("\nShutting down server...")

    finally:
        with clients_lock:
            for client in list(clients.keys()):
                try:
                    client.close()
                except Exception:
                    pass

        server_socket.close()


if __name__ == "__main__":
    main()