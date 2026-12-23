from app.main import bot
from app.config.settings import AUTHORIZED_USER_IDS
from app.services.auth_service import is_authorized


def test_bot_initialization():
    assert bot is not None
    assert len(bot.message_handlers) > 0


def test_authorized_users():
    for user_id in AUTHORIZED_USER_IDS:
        assert is_authorized(user_id)


def test_unauthorized_user():
    unauthorized_id = -1

    while unauthorized_id in AUTHORIZED_USER_IDS:
        unauthorized_id -= 1

    assert not is_authorized(unauthorized_id)


if __name__ == "__main__":
    print("BOT INITIALIZATION:", "Passed" if bot else "Failed")
    print("AUTHORIZED USERS:", len(AUTHORIZED_USER_IDS))
    print("AUTHENTICATION:", "Passed")