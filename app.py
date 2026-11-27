
import os
import uuid
from flask import Flask, request, render_template_string, redirect
from werkzeug.utils import secure_filename
from supabase import create_client

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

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
input {
 width:100%;
 padding:12px;
 margin:12px 0;
 border:1px solid #00bfff;
 border-radius:8px;
 background:#080b13;
 color:white;
}
.song {
 background:#18263a;
 padding:15px;
 margin:12px 0;
 border-radius:10px;
}
audio {width:100%;margin-top:10px}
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
<button type="submit">آپلود آهنگ</button>
</form>
<p>فرمت‌های مجاز: MP3، WAV، OGG، M4A</p>
</div>

<div class="box">
<h2>🔎 جست‌وجوی آهنگ</h2>
<input type="text" id="search"
placeholder="نام آهنگ را بنویسید..."
oninput="searchSongs()">
</div>

<div class="box">
<h2>🎵 آهنگ‌های سایت</h2>
<div id="songs">
{% for song in songs %}
<div class="song" data-name="{{ song.name|lower }}">
<strong>{{ song.name }}</strong>
<audio controls preload="none" src="{{ song.url }}"></audio>
</div>
{% else %}
<p>هنوز آهنگی آپلود نشده است.</p>
{% endfor %}
</div>
<p id="empty" style="display:none">آهنگی پیدا نشد!</p>
</div>

</main>

<footer>NEON MUSIC | ساخته شده با Flask</footer>

<script>
function searchSongs() {
 const query = document.getElementById("search").value.toLowerCase();
 const songs = document.querySelectorAll(".song");
 let count = 0;

 songs.forEach(song => {
   const name = song.dataset.name;
   const match = name.includes(query);
   song.style.display = match ? "block" : "none";
   if (match) count++;
 });

 document.getElementById("empty").style.display =
   count === 0 ? "block" : "none";
}
</script>

</body>
</html>
"""

@app.route("/")
def home():
    try:
        files = supabase.storage.from_("songs").list()
        songs = []

        for item in files:
            name = item.get("name", "")
            if "." in name and name.rsplit(".", 1)[1].lower() in ALLOWED:
                url = supabase.storage.from_("songs").get_public_url(name)
                songs.append({"name": name.split("_", 1)[-1], "url": url})

        return render_template_string(HTML, songs=songs)

    except Exception:
        return "خطا در دریافت آهنگ‌ها", 500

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

    new_name = str(uuid.uuid4()) + "_" + filename

    try:
        supabase.storage.from_("songs").upload(
            new_name,
            file.read(),
            file_options={
                "content-type": file.mimetype or "application/octet-stream"
            }
        )
        return redirect("/")

    except Exception:
        return "آپلود انجام نشد", 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
    
