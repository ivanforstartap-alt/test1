import pytest
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from bot.database.models import Base, User, Card, ModerationStatus
from bot.database.database import Database


@pytest.fixture
async def test_db():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    db = Database("sqlite+aiosqlite:///:memory:")
    db.engine = engine
    db.session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    yield db
    
    await engine.dispose()


@pytest.mark.asyncio
async def test_add_user(test_db):
    user = await test_db.add_user(
        user_id=12345,
        username="testuser",
        first_name="Test"
    )
    
    assert user.id == 12345
    assert user.username == "testuser"
    assert user.first_name == "Test"


@pytest.mark.asyncio
async def test_get_user(test_db):
    await test_db.add_user(
        user_id=12345,
        username="testuser",
        first_name="Test"
    )
    
    user = await test_db.get_user(12345)
    
    assert user is not None
    assert user.id == 12345


@pytest.mark.asyncio
async def test_add_card(test_db):
    await test_db.add_user(
        user_id=12345,
        username="testuser",
        first_name="Test"
    )
    
    card = await test_db.add_card(
        user_id=12345,
        title="Test Product",
        description="This is a test product description",
        price=99.99,
        photo_id="test_photo_id"
    )
    
    assert card.title == "Test Product"
    assert card.price == 99.99
    assert card.status == ModerationStatus.PENDING


@pytest.mark.asyncio
async def test_update_card_status(test_db):
    await test_db.add_user(
        user_id=12345,
        username="testuser",
        first_name="Test"
    )
    
    card = await test_db.add_card(
        user_id=12345,
        title="Test Product",
        description="This is a test product description",
        price=99.99
    )
    
    updated_card = await test_db.update_card_status(card.id, ModerationStatus.APPROVED)
    
    assert updated_card.status == ModerationStatus.APPROVED
    assert updated_card.moderated_at is not None


@pytest.mark.asyncio
async def test_get_approved_cards(test_db):
    await test_db.add_user(
        user_id=12345,
        username="testuser",
        first_name="Test"
    )
    
    card1 = await test_db.add_card(
        user_id=12345,
        title="Product 1",
        description="Description 1",
        price=10.0
    )
    
    card2 = await test_db.add_card(
        user_id=12345,
        title="Product 2",
        description="Description 2",
        price=20.0
    )
    
    await test_db.update_card_status(card1.id, ModerationStatus.APPROVED)
    
    approved_cards = await test_db.get_approved_cards()
    
    assert len(approved_cards) == 1
    assert approved_cards[0].id == card1.id


@pytest.mark.asyncio
async def test_get_pending_cards(test_db):
    await test_db.add_user(
        user_id=12345,
        username="testuser",
        first_name="Test"
    )
    
    card1 = await test_db.add_card(
        user_id=12345,
        title="Product 1",
        description="Description 1",
        price=10.0
    )
    
    card2 = await test_db.add_card(
        user_id=12345,
        title="Product 2",
        description="Description 2",
        price=20.0
    )
    
    pending_cards = await test_db.get_pending_cards()
    
    assert len(pending_cards) == 2


@pytest.mark.asyncio
async def test_update_card_field(test_db):
    await test_db.add_user(
        user_id=12345,
        username="testuser",
        first_name="Test"
    )
    
    card = await test_db.add_card(
        user_id=12345,
        title="Old Title",
        description="Old description",
        price=10.0
    )
    
    updated_card = await test_db.update_card_field(card.id, "title", "New Title")
    
    assert updated_card.title == "New Title"


@pytest.mark.asyncio
async def test_delete_card(test_db):
    await test_db.add_user(
        user_id=12345,
        username="testuser",
        first_name="Test"
    )
    
    card = await test_db.add_card(
        user_id=12345,
        title="Product",
        description="Description",
        price=10.0
    )
    
    result = await test_db.delete_card(card.id)
    
    assert result is True
    
    deleted_card = await test_db.get_card(card.id)
    assert deleted_card is None


@pytest.mark.asyncio
async def test_get_user_statistics(test_db):
    await test_db.add_user(
        user_id=12345,
        username="testuser",
        first_name="Test"
    )
    
    card1 = await test_db.add_card(
        user_id=12345,
        title="Product 1",
        description="Description 1",
        price=10.0
    )
    
    card2 = await test_db.add_card(
        user_id=12345,
        title="Product 2",
        description="Description 2",
        price=20.0
    )
    
    card3 = await test_db.add_card(
        user_id=12345,
        title="Product 3",
        description="Description 3",
        price=30.0
    )
    
    await test_db.update_card_status(card1.id, ModerationStatus.APPROVED)
    await test_db.update_card_status(card2.id, ModerationStatus.REJECTED)
    
    stats = await test_db.get_user_statistics()
    
    assert len(stats) == 1
    assert stats[0]['user_id'] == 12345
    assert stats[0]['total_cards'] == 3
    assert stats[0]['approved'] == 1
    assert stats[0]['rejected'] == 1