from app import app
from dotenv import load_dotenv
#from apminsight import initialize_agent
load_dotenv()

if __name__ == "__main__":
    from waitress import serve
    import os
    port = int(os.environ.get("HTTP_PLATFORM_PORT", "8000"))
    serve(app, host="127.0.0.1", port=port)