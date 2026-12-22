

from flask import Flask

app = Flask(__name__)


@app.route("/internal-endpoint")
def internal_endpoint():
    return {
        "secret": "taki{bl4cklist_is_not_safe}",
        "message": "You reached an internal-only service via SSRF!"
    }


if __name__ == "__main__":

    app.run(host="127.0.0.1", port=9000, debug=False)