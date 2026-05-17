"""
오늘의집 게시물 생성기 - 웹 서버
실행: python3 web_app.py
접속: http://localhost:5000
"""

import json
import base64
import anthropic
from flask import Flask, request, jsonify, render_template
from pathlib import Path

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024  # 최대 20MB

SUPPORTED_MIME = {"image/jpeg", "image/png", "image/webp", "image/gif"}

SYSTEM_PROMPT_TEMPLATE = """당신은 오늘의집 앱 전문 콘텐츠 작가입니다.
사용자가 올린 인테리어/음식 사진을 분석해서 오늘의집 게시물을 작성해주세요.

[오늘의집 게시물 스타일 규칙]
- 제목: 공간/음식 분위기 + 핵심 포인트를 담아 20자 이내로 작성
- 본문: 자연스럽고 따뜻한 말투로 3~5문장. 분위기, 아이템, 팁을 포함
- 해시태그: 15~20개. #인테리어 #홈데코 등 인기 태그 + 사진에 맞는 구체적인 태그

[미션 필수 해시태그 규칙 - 절대 누락 금지]
아래 해시태그는 반드시 해시태그 목록 맨 앞에 포함해야 합니다:
{mission_tags_str}

[출력 형식 - 반드시 아래 형식을 정확히 따르세요]
📌 제목
(제목 내용)

✏️ 본문
(본문 내용)

🏷️ 해시태그
{mission_tags_str} (추가 해시태그 나열)"""


def build_system_prompt(mission_tags: list[str]) -> str:
    tags_str = " ".join(mission_tags) if mission_tags else ""
    return SYSTEM_PROMPT_TEMPLATE.format(mission_tags_str=tags_str)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():
    if "image" not in request.files:
        return jsonify({"error": "이미지 파일이 없습니다."}), 400

    file = request.files["image"]
    if file.filename == "":
        return jsonify({"error": "파일을 선택해주세요."}), 400

    mime_type = file.mimetype
    if mime_type not in SUPPORTED_MIME:
        return jsonify({"error": f"지원하지 않는 형식입니다. (JPG, PNG, WEBP, GIF만 가능)"}), 400

    image_data = base64.standard_b64encode(file.read()).decode("utf-8")

    mission_tags = json.loads(request.form.get("mission_tags", "[]"))
    system_prompt = build_system_prompt(mission_tags)

    try:
        client = anthropic.Anthropic()

        response = client.messages.create(
            model="claude-opus-4-7",
            max_tokens=1024,
            system=[
                {
                    "type": "text",
                    "text": system_prompt,
                    "cache_control": {"type": "ephemeral"},
                }
            ],
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": mime_type,
                                "data": image_data,
                            },
                        },
                        {
                            "type": "text",
                            "text": "이 사진으로 오늘의집 게시물을 작성해주세요.",
                        },
                    ],
                }
            ],
        )

        post = response.content[0].text

        # 미션 해시태그 누락 시 자동 삽입 (안전장치)
        for tag in mission_tags:
            if tag not in post:
                post = post.replace("🏷️ 해시태그\n", f"🏷️ 해시태그\n{tag} ")

        return jsonify({"post": post})

    except anthropic.AuthenticationError:
        return jsonify({"error": "API 키가 올바르지 않습니다. ANTHROPIC_API_KEY를 확인해주세요."}), 500
    except Exception as e:
        return jsonify({"error": f"오류가 발생했습니다: {str(e)}"}), 500


if __name__ == "__main__":
    print("=" * 50)
    print("🏠 오늘의집 게시물 생성기 웹 서버 시작")
    print("📌 브라우저에서 http://localhost:5000 접속하세요")
    print("=" * 50)
    app.run(debug=False, port=5000)
