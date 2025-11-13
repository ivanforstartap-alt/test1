import pytest
from unittest.mock import AsyncMock, MagicMock
from aiogram.types import Message, User, Chat
from aiogram.fsm.context import FSMContext

from bot.filters.custom_filters import IsAdminFilter, PriceValidationFilter
from bot.config import config


@pytest.fixture
def mock_message():
    message = MagicMock(spec=Message)
    message.from_user = MagicMock(spec=User)
    message.from_user.id = 12345
    message.from_user.username = "testuser"
    message.from_user.first_name = "Test"
    message.chat = MagicMock(spec=Chat)
    message.chat.type = "private"
    message.answer = AsyncMock()
    message.answer_photo = AsyncMock()
    return message


@pytest.fixture
def mock_state():
    state = MagicMock(spec=FSMContext)
    state.clear = AsyncMock()
    state.set_state = AsyncMock()
    state.update_data = AsyncMock()
    state.get_data = AsyncMock(return_value={})
    state.get_state = AsyncMock(return_value=None)
    return state


@pytest.mark.asyncio
async def test_is_admin_filter_admin():
    message = MagicMock(spec=Message)
    message.from_user = MagicMock(spec=User)
    message.from_user.id = config.ADMIN_IDS[0] if config.ADMIN_IDS else 999999999
    
    filter_instance = IsAdminFilter()
    
    original_admin_ids = config.ADMIN_IDS.copy()
    config.ADMIN_IDS = [message.from_user.id]
    
    result = await filter_instance(message)
    
    config.ADMIN_IDS = original_admin_ids
    
    assert result is True


@pytest.mark.asyncio
async def test_is_admin_filter_not_admin():
    message = MagicMock(spec=Message)
    message.from_user = MagicMock(spec=User)
    message.from_user.id = 99999
    
    filter_instance = IsAdminFilter()
    result = await filter_instance(message)
    
    assert result is False


@pytest.mark.asyncio
async def test_price_validation_filter_valid():
    message = MagicMock(spec=Message)
    message.text = "99.99"
    
    filter_instance = PriceValidationFilter()
    result = await filter_instance(message)
    
    assert result is True


@pytest.mark.asyncio
async def test_price_validation_filter_valid_comma():
    message = MagicMock(spec=Message)
    message.text = "99,99"
    
    filter_instance = PriceValidationFilter()
    result = await filter_instance(message)
    
    assert result is True


@pytest.mark.asyncio
async def test_price_validation_filter_invalid():
    message = MagicMock(spec=Message)
    message.text = "not a price"
    
    filter_instance = PriceValidationFilter()
    result = await filter_instance(message)
    
    assert result is False


@pytest.mark.asyncio
async def test_price_validation_filter_negative():
    message = MagicMock(spec=Message)
    message.text = "-10.00"
    
    filter_instance = PriceValidationFilter()
    result = await filter_instance(message)
    
    assert result is False


@pytest.mark.asyncio
async def test_price_validation_filter_zero():
    message = MagicMock(spec=Message)
    message.text = "0"
    
    filter_instance = PriceValidationFilter()
    result = await filter_instance(message)
    
    assert result is False