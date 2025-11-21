```python
# flask_app.py
# UptimeRobot yoki boshqa monitoring tizimlari uchun Flask ilovasi
# create_app() funksiyasi bot.py tomonidan chaqiriladi va alohida threadda ishga tushiriladi.

from flask import Flask, jsonify, Response

def create_app():
    app = Flask(__name__)

    @app.route("/")
    def index():
        # Oddiy sahifa — brauzer orqali tekshirish uchun
        return "<h3>PDF Tarjima Bot — Online</h3><p>/health yoki /uptime endpointlarini UptimeRobot uchun ishlating.</p>"

    @app.route("/health")
    def health():
        # UptimeRobot uchun JSON status qaytaradi (200)
        return jsonify(status="ok"), 200

    @app.route("/uptime")
    def uptime():
        # Ba'zida monitoring tizimlar faqat oddiy text kutishadi
        return Response("OK", mimetype="text/plain"), 200

    return app