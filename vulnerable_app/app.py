import ipaddress
import socket
from urllib.parse import urljoin, urlparse

import requests
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

BLOCKED_HOSTS = {"localhost", "127.0.0.1", "0.0.0.0", "169.254.169.254"}
MAX_REDIRECTS = 5
ALLOWED_SCHEMES = {"http", "https"}


def is_blocked(url: str) -> bool:
  
    try:
        parsed = urlparse(url)

        if parsed.scheme.lower() not in ALLOWED_SCHEMES:
            return True

        hostname = parsed.hostname
        if not hostname or not parsed.netloc:
            return True

        hostname = hostname.rstrip(".").lower()
        if hostname in BLOCKED_HOSTS:
            return True

        addresses = {
            result[4][0]
            for result in socket.getaddrinfo(
                hostname, parsed.port, type=socket.SOCK_STREAM
            )
        }
        if not addresses:
            return True

        for address in addresses:
            ip_obj = ipaddress.ip_address(address)
            if (
                ip_obj.is_private or ip_obj.is_loopback
                or ip_obj.is_link_local or ip_obj.is_reserved
                or ip_obj.is_unspecified or ip_obj.is_multicast
            ):
                return True

        return False
    except Exception:
        return True


@app.route("/fetch")
def fetch_vulnerable():
    url = request.args.get("url")
    if not url:
        return jsonify({"error": "missing ?url="}), 400

    if is_blocked(url):
        return jsonify({"error": "blocked by URL validation", "url": url}), 403

    try:
       
        resp = requests.get(url, timeout=5)
        return jsonify({
            "requested_url": url,
            "final_url": resp.url,
            "status_code": resp.status_code,
            "body": resp.text[:1000],
        })
    except requests.RequestException as exc:
        return jsonify({"error": str(exc)}), 502


@app.route("/fetch_secure")
def fetch_secure():
    url = request.args.get("url")
    if not url:
        return jsonify({"error": "missing ?url="}), 400

    current_url = url
    hops = [current_url]

    for _ in range(MAX_REDIRECTS + 1):
        if is_blocked(current_url):
            return jsonify({
                "error": "blocked by URL validation",
                "blocked_url": current_url,
                "hops": hops,
            }), 403

        try:
            resp = requests.get(
                current_url, timeout=5, allow_redirects=False
            )
        except requests.RequestException as exc:
            return jsonify({"error": str(exc), "hops": hops}), 502

        if resp.is_redirect or resp.is_permanent_redirect:
            location = resp.headers.get("Location")
            if not location:
                return jsonify({
                    "error": "redirect with no Location header",
                    "hops": hops,
                }), 502

            
            current_url = urljoin(current_url, location)
            hops.append(current_url)
            continue

        return jsonify({
            "requested_url": url,
            "final_url": current_url,
            "status_code": resp.status_code,
            "body": resp.text[:1000],
            "hops": hops,
        })

    return jsonify({"error": "too many redirects", "hops": hops}), 508


if __name__ == "__main__":

    app.run(host="127.0.0.1", port=5000, debug=False)
