import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock
from redirect_server.main import app, get_redis, get_dynamo, get_config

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

def test_redirect_valid_url_redirects(mock_valid_setup):
    m_redis, _ , _ = mock_valid_setup

    short_id = "abc"
    long_url = "https://google.com"
    m_redis.get_long_url.return_value = long_url 

    response = client.get(f"/{short_id}", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == long_url


def test_redirect_not_found_in_any_source_returns_404(mock_valid_setup):
    m_redis, m_db , _ = mock_valid_setup

    short_id = "abc"

    m_redis.get_long_url.return_value = None
    m_db.get_url_data.return_value = None

    response = client.get(f"/{short_id}", follow_redirects=False)

    assert response.status_code == 404

def test_redirect_missing_in_cache_but_found_in_db_returns_307(mock_valid_setup):
    m_redis, m_db , _ = mock_valid_setup

    short_id = "abc"
    long_url = "https://google.com"

    m_redis.get_long_url.return_value = None
    m_db.get_url_data.return_value = {"long_url": long_url}

    response = client.get(f"/{short_id}", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == long_url


def test_redirect_found_in_cache_returns_307(mock_valid_setup):
    m_redis, m_db , _ = mock_valid_setup

    short_id = "abc"
    long_url = "https://google.com"

    m_redis.get_long_url.return_value = long_url
    m_db.get_url_data.return_value = None

    response = client.get(f"/{short_id}", follow_redirects=False)
    
    assert response.status_code == 307
    assert response.headers["location"] == long_url


def test_stats_from_valid_id_returns_data(mock_valid_setup):
    m_redis, m_db , _ = mock_valid_setup

    short_id = "abc"
    long_url = "https://www.google.com"

    m_redis.get_stats.return_value = {
        'long_url': long_url,
        'clicks': 10,
    }

    response = client.get(f"/stats/{short_id}")

    json_response = response.json()
    url = json_response.get('long_url')
    clicks = json_response.get('clicks')

    assert response.status_code == 200
    assert url == long_url
    assert clicks == 10

def test_stats_not_found_in_any_source_returns_503(mock_valid_setup):
    m_redis, m_db , _ = mock_valid_setup

    short_id = "abc"

    m_redis.get_stats.return_value = None
    m_db.get_url_data.return_value = None

    response = client.get(f"/stats/{short_id}")

    assert response.status_code == 404


def test_redirect_refills_cache_when_found_in_db(mock_valid_setup):
    m_redis, m_db, _ = mock_valid_setup
    short_id = "abc"
    long_url = "https://google.com"

    m_redis.get_long_url.return_value = None
    m_db.get_url_data.return_value = {'long_url': long_url}


    client.get(f"/{short_id}", follow_redirects=False)

    m_redis.add_url.assert_called_once_with(short_id, {'long_url': long_url})

def test_stats_falls_back_to_db_when_redis_fails(mock_valid_setup):
    m_redis, m_db, _ = mock_valid_setup
    short_id = "abc"
    
    m_redis.get_stats.side_effect = Exception("Redis connection lost")
    m_db.get_url_data.return_value = {"long_url": "https://a.com", "clicks": 5}

    response = client.get(f"/stats/{short_id}")

    assert response.status_code == 200
    assert response.json()["clicks"] == 5
    m_db.get_url_data.assert_called_once_with(short_id)


def test_redirect_triggers_db_update_every_10_clicks(mock_valid_setup):
    m_redis, m_db, _ = mock_valid_setup
    short_id = "abc"
    
    m_redis.get_long_url.return_value = "https://google.com"
    m_redis.increment_clicks.return_value = 10 

    client.get(f"/{short_id}", follow_redirects=False)

    m_db.update_clicks.assert_called_once_with(short_id, 10)

