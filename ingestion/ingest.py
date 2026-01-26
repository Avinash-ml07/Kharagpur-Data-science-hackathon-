import time
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os

# usage: python ingestion/ingest.py
# This mocks the Pathway vector store if Pathway is not installed or configured.
# API Main.py calls this as a subprocess.

class MockHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/v1/retrieve':
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            try:
                data = json.loads(body)
                query = data.get('query', '')
                k = data.get('k', 3)
                
                # Mock Evidence
                # In a real system, this queries the vector index
                response_data = [
                    {
                        "text": f"MOCK EVIDENCE for '{query}': The character was known to visit the harbor often. (Chapter 3)",
                        "metadata": {"source": "mock", "chapter": 3}
                    }
                    for _ in range(1) # Return 1 mock result
                ]
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(response_data).encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()

def run():
    print("🚀 Mock Ingestion/Pathway Server starting on port 8000...")
    server_address = ('0.0.0.0', 8000)
    httpd = HTTPServer(server_address, MockHandler)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass

if __name__ == '__main__':
    run()