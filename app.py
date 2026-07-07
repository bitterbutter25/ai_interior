import os
import uuid
from flask import Flask, render_template, request, redirect, url_for, session, jsonify

import ai_backend
import database

app = Flask(__name__)
app.secret_key = "dev-secret-key-change-in-production"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "static", "uploads")
GENERATED_DIR = os.path.join(BASE_DIR, "static", "generated")
ALLOWED_EXT = {"jpg", "jpeg", "png"}

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(GENERATED_DIR, exist_ok=True)


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT


# ── HOME ──────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")


# ── STEP 1: 사진 업로드 ────────────────────────────────
@app.route("/upload", methods=["GET", "POST"])
def upload():
    if request.method == "POST":
        file = request.files.get("photo")
        if not file or file.filename == "":
            return jsonify({"ok": False, "error": "파일이 없습니다."}), 400
        if not allowed_file(file.filename):
            return jsonify({"ok": False, "error": "JPG/PNG 파일만 업로드 가능합니다."}), 400

        ext = file.filename.rsplit(".", 1)[1].lower()
        saved_name = f"upload_{uuid.uuid4().hex[:10]}.{ext}"
        file.save(os.path.join(UPLOAD_DIR, saved_name))

        session["uploaded_file"] = saved_name
        session["original_filename"] = file.filename
        return jsonify({"ok": True, "redirect": url_for("loading")})

    return render_template("upload.html")


# ── AI 분석 로딩 ───────────────────────────────────────
@app.route("/loading")
def loading():
    if "uploaded_file" not in session:
        return redirect(url_for("upload"))
    return render_template("loading.html")


# ── 평면도 확인 ────────────────────────────────────────
@app.route("/floorplan")
def floorplan():
    if "uploaded_file" not in session:
        return redirect(url_for("upload"))
    plan = database.get_floorplan_mock()
    return render_template("floorplan.html", plan=plan)


# ── 프롬프트 입력 ──────────────────────────────────────
@app.route("/prompt")
def prompt():
    if "uploaded_file" not in session:
        return redirect(url_for("upload"))
    return render_template("prompt.html")


# ── AI 생성 (핵심 연동 지점) ────────────────────────────
@app.route("/generate", methods=["POST"])
def generate():
    if "uploaded_file" not in session:
        return jsonify({"ok": False, "error": "업로드된 이미지가 없습니다."}), 400

    data = request.get_json(silent=True) or {}
    prompt_text = data.get("prompt", "")
    tags = data.get("tags", [])

    upload_path = os.path.join(UPLOAD_DIR, session["uploaded_file"])

    # 🔌 실제 AI 이미지 생성 모델 호출 지점 (지금은 mock)
    generated_filename = ai_backend.generate_interior_image(
        upload_path=upload_path,
        output_dir=GENERATED_DIR,
        prompt_text=prompt_text,
        tags=tags,
    )
    description = ai_backend.generate_description(tags, prompt_text)

    session["generated_file"] = generated_filename
    session["ai_description"] = description
    session["style_tags"] = tags

    return jsonify({"ok": True, "redirect": url_for("result")})


# ── 결과 ──────────────────────────────────────────────
@app.route("/result")
def result():
    generated_file = session.get("generated_file")
    description = session.get("ai_description")
    tags = session.get("style_tags", ["Cozy", "Plants", "Warm", "Vintage"])
    return render_template(
        "result.html",
        generated_file=generated_file,
        description=description,
        tags=tags,
    )


# ── 가구 추천 (AJAX API) ───────────────────────────────
@app.route("/recommend")
def recommend():
    item_id = request.args.get("item", "chair-001")
    item = database.get_furniture(item_id)
    if not item:
        return jsonify({"ok": False, "error": "상품을 찾을 수 없습니다."}), 404
    return jsonify({"ok": True, "item": item})


if __name__ == "__main__":
    app.run(debug=True)
