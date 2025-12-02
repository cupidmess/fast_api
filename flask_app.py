from flask import Flask, request
from mangum import Mangum
from main import app as fastapi_app  # Import your FastAPI app

# Mangum handler to bridge FastAPI (ASGI) → WSGI
handler = Mangum(fastapi_app)

# Create Flask WSGI app
flask_app = Flask(__name__)

# Catch all routes and methods
@flask_app.route("/", defaults={"path": ""}, methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
@flask_app.route("/<path:path>", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
def catch_all(path):
    event = {
        "httpMethod": request.method,
        "path": "/" + path,
        "headers": dict(request.headers),
        "body": request.get_data(as_text=True),
        "queryStringParameters": request.args.to_dict(),
    }

    response = handler(event, None)

    # Convert Mangum response to Flask response
    return (response.get("body", ""), response.get("statusCode", 200), response.get("headers", {}))
