from fastapi.testclient import TestClient

from api import app


client = TestClient(app)


def test_health_endpoint_reports_database_status():
    response = client.get('/health')
    assert response.status_code == 200
    body = response.json()
    assert body['status'] == 'healthy'
    assert 'database' in body
    assert body['database'] in {'up', 'down'}


def test_flights_endpoint_supports_default_pagination_and_fields():
    response = client.get('/api/flights/', params={'page': 1, 'limit': 5})
    assert response.status_code == 200
    body = response.json()
    assert body['success'] is True
    assert body['page'] == 1
    assert body['limit'] == 5
    assert 'flights' in body
    assert isinstance(body['flights'], list)
    if body['flights']:
        first = body['flights'][0]
        required = {
            'id', 'airline', 'flight_number', 'origin', 'destination',
            'departure_date', 'departure_time', 'arrival_time', 'duration',
            'stops', 'price', 'currency', 'price_inr', 'exchange_rate',
            'source', 'scraped_at'
        }
        assert required.issubset(first.keys())


def test_flights_endpoint_supports_filters_sort_and_pagination():
    response = client.get(
        '/api/flights/',
        params={
            'origin': 'MAA',
            'destination': 'BOM',
            'departure_date': '2026-09-24',
            'max_price_inr': 5000,
            'max_stops': 1,
            'sort': 'price_inr_desc',
            'page': 1,
            'limit': 5,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body['count'] >= 0
    assert body['page'] == 1
    assert body['limit'] == 5
    assert 'total_pages' in body


def test_flights_endpoint_rejects_invalid_limits():
    response = client.get('/api/flights/', params={'limit': 101})
    assert response.status_code == 422
