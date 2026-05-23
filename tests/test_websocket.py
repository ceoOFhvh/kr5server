from starlette.websockets import WebSocketDisconnect


def test_connect_to_room_with_username(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        assert websocket.receive_json() == {
            "type": "user_joined",
            "room_id": "python",
            "username": "alice",
        }


def test_missing_username_is_closed_with_1008(client):
    try:
        with client.websocket_connect("/ws/rooms/python"):
            raise AssertionError("Connection should be rejected")
    except WebSocketDisconnect as exc:
        assert exc.code == 1008


def test_send_message_and_receive_response(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        websocket.receive_json()
        websocket.send_json({"type": "message", "text": "Всем привет"})

        assert websocket.receive_json() == {
            "type": "message",
            "room_id": "python",
            "username": "alice",
            "text": "Всем привет",
        }


def test_two_clients_in_same_room_receive_same_message(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as alice:
        alice.receive_json()
        with client.websocket_connect("/ws/rooms/python?username=bob") as bob:
            assert alice.receive_json()["username"] == "bob"
            assert bob.receive_json()["username"] == "bob"

            alice.send_json({"type": "message", "text": "hello"})
            expected = {
                "type": "message",
                "room_id": "python",
                "username": "alice",
                "text": "hello",
            }
            assert alice.receive_json() == expected
            assert bob.receive_json() == expected


def test_users_from_different_rooms_are_separated(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as alice:
        alice.receive_json()
        with client.websocket_connect("/ws/rooms/js?username=bob") as bob:
            bob.receive_json()

            alice.send_json({"type": "message", "text": "python only"})

            assert alice.receive_json()["room_id"] == "python"
            assert client.get("/rooms/python/users").json()["users"] == ["alice"]
            assert client.get("/rooms/js/users").json()["users"] == ["bob"]


def test_too_long_message_returns_error(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        websocket.receive_json()
        websocket.send_json({"type": "message", "text": "x" * 301})

        assert websocket.receive_json() == {
            "type": "error",
            "detail": "Message is too long",
        }


def test_disconnected_user_is_removed_from_room(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        websocket.receive_json()
        assert client.get("/rooms/python/users").json()["users"] == ["alice"]

    assert client.get("/rooms/python/users").json()["users"] == []
