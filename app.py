import os
import time
from flask import Flask, render_template, session, request, redirect, url_for, jsonify, abort

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-only-secret-change-me")

def live_enabled() -> bool:
    # Accepts: 1/true/yes/on (case-insensitive)
    return os.getenv("LIVE_SESSION_ENABLED", "0").strip().lower() in {"1", "true", "yes", "on"}

@app.get("/")
def home():
    return render_template("index.html", live_enabled=live_enabled())

@app.get("/set-session")
def set_session():
    for k, v in request.args.items():
        session[k] = v
    session["visits"] = int(session.get("visits", 0)) + 1
    return redirect(url_for("session_live"))

@app.get("/clear-session")
def clear_session():
    session.clear()
    return redirect(url_for("session_live"))

@app.get("/session-live")
def session_live():
    return render_template("session_live.html", live_enabled=live_enabled())

@app.get("/session-stream")
def session_stream():
    # Hard gate: if disabled, pretend it doesn't exist
    if not live_enabled():
        abort(404)

    return jsonify({
        "ts": time.time(),
        "session": dict(session),
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
