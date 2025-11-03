import os
import sqlite3
from flask import Flask, jsonify, request, render_template

app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database", "sqlite.db")

# --- 데이터베이스 연결 함수 ---
def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/worldcups", methods=["GET"])
def get_worldcups():
    conn = get_db_connection()

    # 모든 월드컵 가져오기
    worldcups = conn.execute("SELECT * FROM WorldCups").fetchall()
    
    result = []
    for wc in worldcups:
        photos = conn.execute(
            "SELECT id, name, url FROM Photos WHERE worldcup_id = ? ORDER BY id ASC", 
            (wc["id"],)
        ).fetchall()

        photo_list = []
        for p in photos:
            photo_list.append({
                "id": p["id"],
                "name": p["name"],
                "url": p["url"]
            })

        # image1, image2 기본값 None 처리
        image1_id = image1_name = image1_url = None
        image2_id = image2_name = image2_url = None

        # 첫 번째 사진
        if len(photos) > 0:
            image1_id = photos[0]["id"]
            image1_name = photos[0]["name"]
            image1_url = photos[0]["url"]

        # 두 번째 사진
        if len(photos) > 1:
            image2_id = photos[1]["id"]
            image2_name = photos[1]["name"]
            image2_url = photos[1]["url"]

        total_photos = len(photos)
        maxCards_text = f"총 {total_photos}명의 후보 중 무작위 8명이 대결합니다."

        result.append({
            "id": wc["id"],
            "title": wc["title"],
            "description": wc["description"],
            "photos": photo_list,
            "image1_id": image1_id,
            "image1_name": image1_name,
            "image1_url": image1_url,
            "image2_id": image2_id,
            "image2_name": image2_name,
            "image2_url": image2_url,
            "maxCards": maxCards_text 
        })

    conn.close()
    
    # data 키로 감싸서 리턴
    return jsonify({"data": result})



# --- 특정 월드컵의 사진들 조회 ---
@app.route("/worldcups/<int:wc_id>/photos", methods=["GET"])
def get_photos(wc_id):
    conn = get_db_connection()
    photos = conn.execute("SELECT * FROM Photos WHERE worldcup_id = ?", (wc_id,)).fetchall()
    conn.close()
    result = []
    for p in photos:
        result.append({
            "id": p["id"],
            "name": p["name"],
            "url": p["url"]
        })
    return jsonify(result)

# --- 월드컵 생성 (ID 자동 증가) ---
@app.route("/worldcups", methods=["POST"])
def create_worldcup():
    data = request.get_json()
    title = data.get("title")
    description = data.get("description", "")

    conn = get_db_connection()
    cur = conn.cursor()

    # --- ID 자동 증가 ---
    cur.execute("INSERT INTO WorldCups (title, description) VALUES (?, ?)", (title, description))
    new_id = cur.lastrowid

    conn.commit()
    conn.close()
    return jsonify({"message": "월드컵 생성 완료", "id": new_id})

# --- 사진 추가 (사진ID = 월드컵ID 기준 +1씩 증가) ---
@app.route("/worldcups/<int:wc_id>/photos", methods=["POST"])
def add_photo(wc_id):
    data = request.get_json()
    name = data.get("name")
    url = data.get("url")

    conn = get_db_connection()
    cur = conn.cursor()

    # --- 1. 같은 월드컵에 있는 사진 중 최대 ID 가져오기 ---
    cur.execute("SELECT MAX(id) as max_id FROM Photos WHERE worldcup_id = ?", (wc_id,))
    row = cur.fetchone()
    if row["max_id"]:   
        new_id = row["max_id"] + 1
    else:
        new_id = wc_id  + 1  # 첫 사진이면 월드컵 +1

    # --- 2. 사진 추가 ---
    cur.execute(
        "INSERT INTO Photos (id, name, url, worldcup_id) VALUES (?, ?, ?, ?)",
        (new_id, name, url, wc_id)
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "사진 추가 완료", "photo_id": new_id})

# --- 월드컵 웹 페이지 보기 ---
@app.route("/worldcups/<int:wc_id>/view")
def view_worldcup(wc_id):
    conn = get_db_connection()
    worldcup = conn.execute("SELECT * FROM WorldCups WHERE id = ?", (wc_id,)).fetchone()
    photos = conn.execute("SELECT * FROM Photos WHERE worldcup_id = ?", (wc_id,)).fetchall()
    conn.close()

    if not worldcup:
        return "해당 월드컵이 없습니다.", 404

    return render_template("worldcup.html", worldcup=worldcup, photos=photos)

if __name__ == "__main__":
    app.run(debug=False  )
