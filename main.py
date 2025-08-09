import http.server
import socketserver
import urllib.parse
import socket
import json
from datetime import datetime
import threading
import os
import mimetypes
from pymongo import MongoClient

class HTTPHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_html_file('frontend/index.html')
        elif self.path == '/message':
            self.send_html_file('frontend/message.html')
        elif self.path.startswith('/static/'):
            self.send_static_file(self.path[8:])  # Remove '/static/' prefix
        else:
            self.send_html_file('frontend/error.html', 404)

    def do_POST(self):
        if self.path == '/message':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = urllib.parse.parse_qs(post_data.decode('utf-8'))

            # Send data to socket server
            self.send_to_socket_server(data)

            # Redirect back to message page
            self.send_response(302)
            self.send_header('Location', '/message')
            self.end_headers()
        else:
            self.send_html_file('frontend/error.html', 404)

    def send_html_file(self, filepath, status_code=200):
        try:
            with open(filepath, 'rb') as file:
                content = file.read()
            self.send_response(status_code)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(content)
        except FileNotFoundError:
            self.send_response(404)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(b'<html><body><h1>404 Not Found</h1></body></html>')

    def send_static_file(self, filepath):
        try:
            full_path = os.path.join('frontend', filepath)
            with open(full_path, 'rb') as file:
                content = file.read()

            # Determine content type
            content_type, _ = mimetypes.guess_type(full_path)
            if content_type is None:
                content_type = 'application/octet-stream'

            self.send_response(200)
            self.send_header('Content-type', content_type)
            self.end_headers()
            self.wfile.write(content)
        except FileNotFoundError:
            self.send_html_file('frontend/error.html', 404)

    def send_to_socket_server(self, data):
        try:
            # Prepare data for socket server
            message_data = {
                'username': data.get('username', [''])[0],
                'message': data.get('message', [''])[0]
            }

            # Send via UDP socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(json.dumps(message_data).encode('utf-8'), ('localhost', 5001))
            sock.close()
        except Exception as e:
            print(f"Error sending to socket server: {e}")

# Socket Server
def socket_server():
    mongo_uri = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')

    try:
        client = MongoClient(mongo_uri)
        db = client.message_db
        collection = db.messages
        print(f"Connected to MongoDB at {mongo_uri}")
    except Exception as e:
        print(f"MongoDB connection error: {e}")
        return

    # Create UDP socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(('0.0.0.0', 5001))  # Bind to all interfaces for Docker
    print("Socket server listening on port 5001")

    while True:
        try:
            data, addr = sock.recvfrom(1024)
            message_data = json.loads(data.decode('utf-8'))

            # Add timestamp
            document = {
                'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f'),
                'username': message_data['username'],
                'message': message_data['message']
            }

            # Save to MongoDB
            collection.insert_one(document)
            print(f"Saved message from {document['username']}: {document['message']}")

        except Exception as e:
            print(f"Socket server error: {e}")

# HTTP Server
def http_server():
    handler = HTTPHandler
    with socketserver.TCPServer(("0.0.0.0", 3000), handler) as httpd:  # Bind to all interfaces for Docker
        print("HTTP Server serving at port 3000")
        httpd.serve_forever()

if __name__ == "__main__":
    # Start socket server in separate thread
    socket_thread = threading.Thread(target=socket_server, daemon=True)
    socket_thread.start()

    # Start HTTP server
    http_server()
