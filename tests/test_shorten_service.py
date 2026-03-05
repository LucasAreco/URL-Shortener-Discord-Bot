import pytest
from fastapi.testclient import TestClient
from creator_api.main import app, get_config, get_dynamo, get_redis
from unittest.mock import MagicMock

client = TestClient(app)

@pytest.fixture
def mock_valid_setup():
    m_redis = MagicMock()
    m_db = MagicMock()
    m_config = MagicMock()

    m_redis.get_next_id.return_value = 1
    m_config.alphabet_shuffled = "abcdef123456"
    m_config.base_url = "http://localhost/"

    app.dependency_overrides[get_redis] = lambda: m_redis
    app.dependency_overrides[get_dynamo] = lambda: m_db
    app.dependency_overrides[get_config] = lambda: m_config

    yield m_redis, m_db, m_config

    app.dependency_overrides.clear()

@pytest.fixture
def mock_redis_down_setup():
    m_db = MagicMock()
    m_config = MagicMock()

    m_config.alphabet_shuffled = "abcdef123456"
    m_config.base_url = "http://localhost/"

    app.dependency_overrides[get_dynamo] = lambda: m_db
    app.dependency_overrides[get_config] = lambda: m_config

    yield m_db, m_config

    app.dependency_overrides.clear()

def test_shorten_valid_http_input_returns_200(mock_valid_setup):
    response = client.post("/shorten", params={"long_url": "http://google.com", "expires_days": 1})
    assert response.status_code == 200
    assert response.json().get('shorten_url') == "http://localhost/b"

def test_shorten_valid_http_input_returns_200(mock_valid_setup):
    response = client.post("/shorten", params={"long_url": "https://google.com", "expires_days": 1})
    assert response.status_code == 200
    assert response.json().get('shorten_url') == "http://localhost/b"

def test_shorten_negative_days_returns_422(mock_valid_setup):
    response = client.post("/shorten", params={"long_url": "https://google.com", "expires_days": -1})
    assert response.status_code == 422

def test_shorten_decimal_days_returns_422(mock_valid_setup):
    response = client.post("/shorten", params={"long_url": "https://google.com", "expires_days": 2.1})
    assert response.status_code == 422

def test_shorten_url_without_protocol_returns_422(mock_valid_setup):
    response = client.post("/shorten", params={"long_url": "google.com", "expires_days": 1})
    assert response.status_code == 422

def test_shorten_url_without_extension_returns_422(mock_valid_setup):
    response = client.post("/shorten", params={"long_url": "https://google", "expires_days": 1})
    assert response.status_code == 422

def test_shorten_invalid_url_returns_422(mock_valid_setup):
    response = client.post("/shorten", params={"long_url": "www", "expires_days": 1})
    assert response.status_code == 422

def test_shorten_redis_down_returns_500(mock_redis_down_setup):
    response = client.post("/shorten", params={"long_url": "https://google.com", "expires_days": 1})
    assert response.status_code == 500


def test_shorten_valid_input_persists_in_db(mock_valid_setup):
    _, m_db, _ = mock_valid_setup
    
    long_url = "https://google.com"
    response = client.post("/shorten", params={"long_url": long_url, "expires_days": 1})
    
    assert response.status_code == 200

    m_db.save_url.assert_called_once() 
    args, kwargs = m_db.save_url.call_args
    assert args[0]['long_url'] == long_url

def test_shorten_valid_input_persists_in_cache(mock_valid_setup):
    m_redis, _ , _ = mock_valid_setup
    
    long_url = "https://google.com"
    response = client.post("/shorten", params={"long_url": long_url, "expires_days": 1})
    
    assert response.status_code == 200

    m_redis.add_url.assert_called_once() 
    args, kwargs = m_redis.add_url.call_args
    assert args[0] == 'b'

def test_shorten_url_cache_write_fails_still_returns_200(mock_valid_setup):
    m_redis, m_db, _ = mock_valid_setup

    m_redis.get_next_id.return_value = 1
    m_redis.add_url.side_effect = Exception("Redis Write Error")
    
    response = client.post("/shorten", params={"long_url": "https://google.com", "expires_days": 1})

    assert response.status_code == 200
    m_db.save_url.assert_called_once()


def test_shorten_url_db_write_fails_returns_503(mock_valid_setup):
    _ , m_db, _ = mock_valid_setup
    
    m_db.save_url.side_effect = Exception("DynamoDB Down")
    
    response = client.post("/shorten", params={"long_url": "https://google.com", "expires_days": 1})
    assert response.status_code == 503