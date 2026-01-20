"""Basic tests for the API."""
import pytest
from starter_interview_swe_python.main import app
from starter_interview_swe_python.db import clear_database


@pytest.fixture
def client():
    clear_database()
    with app.test_client() as client:
        yield client


# POST /data tests

def test_post_valid_data(client):
    data = "1649941817 Voltage 1.34\n1649941818 Current 12.0"
    response = client.post('/data', data=data, content_type='text/plain')
    assert response.json == {"success": True}


def test_post_rejects_malformed(client):
    data = "1649941817 Voltage 1.34\n1649941818 1.35"  # missing name
    response = client.post('/data', data=data, content_type='text/plain')
    assert response.json == {"success": False}


def test_post_rejects_empty(client):
    response = client.post('/data', data='', content_type='text/plain')
    assert response.json == {"success": False}


# GET /data tests

def test_get_returns_readings(client):
    client.post('/data', data="1649941817 Voltage 1.34", content_type='text/plain')
    response = client.get('/data?from=2022-04-14&to=2022-04-15')
    
    assert len(response.json) == 1
    assert response.json[0]['name'] == 'Voltage'


def test_get_calculates_power(client):
    # avg voltage = 1.345, avg current = 13.0, power = 17.485
    client.post('/data', data="""1649941817 Voltage 1.34
1649941818 Voltage 1.35
1649941817 Current 12.0
1649941818 Current 14.0""", content_type='text/plain')
    
    response = client.get('/data?from=2022-04-14&to=2022-04-15')
    
    power = [r for r in response.json if r['name'] == 'Power']
    assert len(power) == 1
    assert abs(power[0]['value'] - 17.485) < 0.01


def test_get_requires_both_params(client):
    assert client.get('/data?from=2022-04-14').json == {"success": False}
    assert client.get('/data?to=2022-04-15').json == {"success": False}