def app(environ, start_response):
    data = b"OK from FastCGI"
    start_response("200 OK", [
        ("Content-Type", "text/plain"),
        ("Content-Length", str(len(data)))
    ])
    return [data]
