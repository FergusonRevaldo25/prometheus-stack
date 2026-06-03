from flask import Flask, Response, request
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST, REGISTRY
import random
import time
import threading

app = Flask(__name__)

# Define metrics
REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint', 'status'])
REQUEST_DURATION = Histogram('http_request_duration_seconds', 'HTTP request duration', ['method', 'endpoint'])
ACTIVE_USERS = Gauge('active_users', 'Number of active users')
CUSTOM_METRIC = Gauge('custom_metric_value', 'A custom metric for demonstration')

# Simulate changing metrics
def update_metrics():
    while True:
        ACTIVE_USERS.set(random.randint(0, 100))
        CUSTOM_METRIC.set(random.uniform(0, 1000))
        time.sleep(5)

# Start background thread
thread = threading.Thread(target=update_metrics, daemon=True)
thread.start()

@app.route('/metrics')
def metrics():
    """Expose metrics for Prometheus scraping"""
    return Response(generate_latest(REGISTRY), mimetype=CONTENT_TYPE_LATEST)

@app.route('/api/data')
def get_data():
    """API endpoint that generates metrics"""
    start_time = time.time()
    endpoint = '/api/data'
    method = 'GET'
    
    # Simulate processing
    delay = random.uniform(0.01, 0.1)
    time.sleep(delay)
    
    # Track request duration
    REQUEST_DURATION.labels(method=method, endpoint=endpoint).observe(time.time() - start_time)
    
    # Increment request counter
    REQUEST_COUNT.labels(method=method, endpoint=endpoint, status='200').inc()
    
    return {'status': 'success', 'data': 'sample data', 'processing_time': delay}

@app.route('/api/users')
def get_users():
    """Another endpoint to generate different metrics"""
    start_time = time.time()
    endpoint = '/api/users'
    method = 'GET'
    
    # Simulate database query
    time.sleep(random.uniform(0.05, 0.2))
    
    REQUEST_DURATION.labels(method=method, endpoint=endpoint).observe(time.time() - start_time)
    REQUEST_COUNT.labels(method=method, endpoint=endpoint, status='200').inc()
    
    users = [{'id': i, 'name': f'User {i}'} for i in range(random.randint(1, 20))]
    return {'users': users, 'count': len(users)}

@app.route('/api/error')
def generate_error():
    """Endpoint that sometimes generates errors"""
    if random.random() < 0.3:
        REQUEST_COUNT.labels(method='GET', endpoint='/api/error', status='500').inc()
        return {'error': 'Internal Server Error'}, 500
    else:
        REQUEST_COUNT.labels(method='GET', endpoint='/api/error', status='200').inc()
        return {'status': 'ok'}

@app.route('/')
def home():
    return {
        'service': 'Prometheus Metrics Demo',
        'endpoints': {
            '/metrics': 'Prometheus metrics endpoint',
            '/api/data': 'Sample data endpoint',
            '/api/users': 'Users endpoint',
            '/api/error': 'Error simulation endpoint'
        }
    }

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
