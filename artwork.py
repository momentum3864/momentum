
import json
import database

# 축하 메시지 데이터가 올바른지 검증하는 함수
def validate_messages(messages):
    if not isinstance(messages, list):
        raise ValueError("메시지 데이터 형식이 올바르지 않습니다.")

    for message in messages:
        if not isinstance(message, dict):
            raise ValueError("메시지 형식이 올바르지 않습니다.")

        required_fields = ["id", "name", "content"]

        for field in required_fields:
            if field not in message:
                raise ValueError(f"메시지에 {field} 항목이 없습니다.")

        if not str(message["name"]).strip():
            raise ValueError("작성자 이름이 비어 있습니다.")

        if not str(message["content"]).strip():
            raise ValueError("메시지 내용이 비어 있습니다.")

    return True


# 축하 메시지를 작품 데이터로 생성하는 함수
def create_artwork(shape="tree"):
    messages = database.get_messages()

    validate_messages(messages)

    artwork_data = {
        "shape": shape,
        "message_count": len(messages),
        "messages": messages
    }

    return artwork_data


# 축하 이벤트를 실행하는 공통 함수
def execute_celebration(source, shape="tree"):
    db = database.acquire_celebration_lock()

    if db is None:
        return {
            "success": False,
            "message": "이미 축하 이벤트가 실행 중입니다."
        }

    try:
        artwork = create_artwork(shape)

        artwork_json = json.dumps(
            artwork,
            ensure_ascii=False,
            default=str
        )

        artwork_id = database.insert_artwork(artwork_json)

        event_id = database.insert_trigger_event(
            source,
            "success",
            artwork_id
        )

        return {
            "success": True,
            "event_id": event_id,
            "artwork_id": artwork_id,
            "message_count": artwork["message_count"],
            "shape": artwork["shape"]
        }

    except Exception as e:
        try:
            database.insert_trigger_event(
                source,
                "failed",
                None
            )
        except Exception as log_error:
            print("실패 이벤트 기록 오류:", log_error)

        return {
            "success": False,
            "error": str(e)
        }

    finally:
        database.release_celebration_lock(db)

