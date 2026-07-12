def stream_response(text):
    """Stream response text word by word."""
    words = text.split()
    for word in words:
        yield word + " "