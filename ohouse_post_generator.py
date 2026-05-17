"""
오늘의집 게시물 자동 생성기
사용법: python3 ohouse_post_generator.py <이미지파일경로>
"""

import sys
import base64
import anthropic
from pathlib import Path

SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}

MISSION_HASHTAGS = ["#플레이팅장인", "#오홈스토랑"]

SYSTEM_PROMPT = """당신은 오늘의집 앱 전문 콘텐츠 작가입니다.
사용자가 올린 인테리어/음식 사진을 분석해서 오늘의집 게시물을 작성해주세요.

[오늘의집 게시물 스타일 규칙]
- 제목: 공간/음식 분위기 + 핵심 포인트를 담아 20자 이내로 작성
- 본문: 자연스럽고 따뜻한 말투로 3~5문장. 분위기, 아이템, 팁을 포함
- 해시태그: 15~20개. #인테리어 #홈데코 등 인기 태그 + 사진에 맞는 구체적인 태그

[미션 필수 해시태그 규칙 - 절대 누락 금지]
아래 해시태그는 반드시 해시태그 목록 맨 앞에 포함해야 합니다:
#플레이팅장인 #오홈스토랑

[출력 형식 - 반드시 아래 형식을 정확히 따르세요]
📌 제목
(제목 내용)

✏️ 본문
(본문 내용)

🏷️ 해시태그
#플레이팅장인 #오홈스토랑 (추가 해시태그 나열)"""


def load_image(image_path: str) -> tuple[str, str]:
    path = Path(image_path)

    if not path.exists():
        raise FileNotFoundError(f"파일을 찾을 수 없습니다: {image_path}")

    ext = path.suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"지원하지 않는 형식입니다. 지원: {', '.join(SUPPORTED_EXTENSIONS)}")

    media_type_map = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".webp": "image/webp",
        ".gif": "image/gif",
    }

    with open(path, "rb") as f:
        image_data = base64.standard_b64encode(f.read()).decode("utf-8")

    return image_data, media_type_map[ext]


def generate_post(image_path: str) -> str:
    client = anthropic.Anthropic()

    print(f"📸 이미지 로딩 중: {image_path}")
    image_data, media_type = load_image(image_path)

    print("🤖 Claude가 사진을 분석하고 게시물을 작성 중...")

    response = client.messages.create(
        model="claude-opus-4-7",
        max_tokens=1024,
        system=[
            {
                "type": "text",
                "text": SYSTEM_PROMPT,
                "cache_control": {"type": "ephemeral"},  # 시스템 프롬프트 캐싱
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
                            "media_type": media_type,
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

    # 캐시 사용 현황 출력
    usage = response.usage
    cache_created = getattr(usage, "cache_creation_input_tokens", 0) or 0
    cache_read = getattr(usage, "cache_read_input_tokens", 0) or 0
    if cache_read > 0:
        print(f"💾 캐시 적중 ({cache_read} 토큰 절약)\n")
    elif cache_created > 0:
        print(f"💾 캐시 저장 완료 (다음 실행부터 빠르게 처리됩니다)\n")

    post = response.content[0].text

    # 미션 해시태그 누락 시 자동 삽입 (안전장치)
    for tag in MISSION_HASHTAGS:
        if tag not in post:
            post = post.replace("🏷️ 해시태그\n", f"🏷️ 해시태그\n{tag} ")

    return post


def main():
    if len(sys.argv) < 2:
        print("사용법: python3 ohouse_post_generator.py <이미지파일경로>")
        print("예시: python3 ohouse_post_generator.py ./my_room.jpg")
        sys.exit(1)

    image_path = sys.argv[1]

    try:
        post = generate_post(image_path)
        print("=" * 50)
        print("✅ 오늘의집 게시물 완성!")
        print("=" * 50)
        print(post)
        print("=" * 50)
        print("\n📋 위 내용을 복사해서 오늘의집 앱에 붙여넣으세요!")

    except FileNotFoundError as e:
        print(f"❌ 오류: {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"❌ 오류: {e}")
        sys.exit(1)
    except anthropic.AuthenticationError:
        print("❌ API 키 오류: ANTHROPIC_API_KEY 환경변수를 설정해주세요.")
        print("   export ANTHROPIC_API_KEY='your-api-key'")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 예상치 못한 오류: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
