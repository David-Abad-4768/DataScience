from app.domain.message_type import MessageTypeEnum


def test_enum_members_exist():
    # Check that both enum members are defined
    assert hasattr(MessageTypeEnum, "SYSTEM")
    assert hasattr(MessageTypeEnum, "CLIENT")


def test_enum_values():
    # Check the actual string values of the enum
    assert MessageTypeEnum.SYSTEM.value == "system"
    assert MessageTypeEnum.CLIENT.value == "client"


def test_enum_from_value():
    # Ensure that creating from string works as expected
    assert MessageTypeEnum("system") == MessageTypeEnum.SYSTEM
    assert MessageTypeEnum("client") == MessageTypeEnum.CLIENT
