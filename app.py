
import os
import uuid
from flask import Flask, request, render_template_string, send_from_directory
from werkzeug.utils import secure_filename

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024

ALLOWED = {"mp3", "wav", "ogg", "m4a"}

HTML = """
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>NEON MUSIC</title>
<style>
* {box-sizing:border-box}
body {
    margin:0;
    background:#080b13;
    color:white;
    font-family:Tahoma,sans-serif;
}
header {
    padding:25px 15px;
    text-align:center;
    background:#101827;
    border-bottom:2px solid #00d9ff;
}
h1 {
    color:#00d9ff;
    text-shadow:0 0 15px #00bfff;
}
main {
    max-width:650px;
    margin:25px auto;
    padding:15px;
}
.box {
    background:#111a2a;
    border:1px solid #00bfff;
    border-radius:15px;
    padding:20px;
    margin-bottom:20px;
}
button {
    background:#00bfff;
    color:#001018;
    border:0;
    padding:12px 20px;
    border-radius:8px;
    font-weight:bold;
    cursor:pointer;
}
input {max-width:100%;margin:15px 0}
.song {
    background:#18263a;
    padding:15px;
    margin:12px 0;
    border-radius:10px;
}
audio {width:100%;margin-top:10px}
a {color:#00d9ff}
footer {text-align:center;color:#777;padding:25px}
</style>
</head>
<body>

<header>
<h1>🎧 NEON MUSIC</h1>
<p>دنیای موسیقی تو</p>
</header>

<main>
<div class="box">
<h2>آپلود آهنگ جدید</h2>
<form action="/upload" method="POST" enctype="multipart/form-data">
<input type="file" name="music" accept=".mp3,.wav,.ogg,.m4a" required>
<br>
<button type="submit">آپلود آهنگ</button>
</form>
<p>فرمت‌های مجاز: MP3، WAV، OGG، M4A</p>
</div>

<div class="box">
<h2>🎵 آهنگ‌های سایت</h2>
{% for song in songs %}
<div class="song">
<strong>{{ song }}</strong>
<audio controls preload="none">
<source src="/music/{{ song }}">
</audio>
</div>
{% else %}
<p>هنوز آهنگی آپلود نشده است.</p>
{% endfor %}
</div>
</main>

<footer>NEON MUSIC | ساخته شده با Flask</footer>
</body>
</html>
"""

@app.route("/")
def home():
    songs = sorted(os.listdir(UPLOAD_FOLDER))
    songs = [s for s in songs if "." in s and
             s.rsplit(".", 1)[1].lower() in ALLOWED]
    return render_template_string(HTML, songs=songs)

@app.route("/upload", methods=["POST"])
def upload():
    file = request.files.get("music")

    if not file or not file.filename:
        return "فایلی انتخاب نشده است", 400

    filename = secure_filename(file.filename)

    if "." not in filename:
        return "فرمت فایل معتبر نیست", 400

    ext = filename.rsplit(".", 1)[1].lower()

    if ext not in ALLOWED:
        return "این فرمت مجاز نیست", 400

    new_name = str(uuid.uuid4()) + "." + ext
    file.save(os.path.join(UPLOAD_FOLDER, new_name))

    return '<meta charset="utf-8"><p>آهنگ آپلود شد!</p><a href="/">بازگشت</a>'

@app.route("/music/<path:filename>")
def music(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
  
