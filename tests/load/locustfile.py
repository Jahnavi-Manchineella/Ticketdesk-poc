"""
Locust load test for TicketDesk API.

POC brief requirement: 20 users, 5 minutes.

Run (headless):
  locust -f tests/load/locustfile.py \
    --host=https://your-cloudfront-domain.cloudfront.net \
    --users=20 \
    --spawn-rate=2 \
    --run-time=5m \
    --headless \
    --html=docs/load-test-report.html

Run (web UI):
  locust -f tests/load/locustfile.py --host=http://localhost:8000
"""
import random
import uuid

from locust import HttpUser, TaskSet, between, task


SAMPLE_TITLES = [
    "Cannot access email",
    "Printer offline",
    "VPN connection drops",
    "Laptop overheating",
    "Password reset needed",
    "Software installation request",
    "Monitor flickering",
    "Keyboard not working",
]


class TicketBehavior(TaskSet):
    """Simulates a support engineer using TicketDesk."""

    def on_start(self):
        """Create a ticket at the start of each simulated user session."""
        res = self.client.post(
            "/api/v1/tickets",
            json={
                "title": random.choice(SAMPLE_TITLES),
                "description": "Load test ticket – auto-generated",
                "priority": random.choice(["low", "medium", "high"]),
                "created_by": f"load-user-{uuid.uuid4().hex[:6]}",
            },
            name="/api/v1/tickets [POST]",
        )
        if res.status_code == 201:
            self.ticket_id = res.json()["id"]
        else:
            self.ticket_id = None

    @task(5)
    def list_tickets(self):
        self.client.get("/api/v1/tickets", name="/api/v1/tickets [GET list]")

    @task(3)
    def get_ticket(self):
        if self.ticket_id:
            self.client.get(
                f"/api/v1/tickets/{self.ticket_id}",
                name="/api/v1/tickets/{id} [GET]",
            )

    @task(2)
    def create_ticket(self):
        self.client.post(
            "/api/v1/tickets",
            json={
                "title": random.choice(SAMPLE_TITLES),
                "description": "Load test",
                "priority": "medium",
                "created_by": "load-tester",
            },
            name="/api/v1/tickets [POST]",
        )

    @task(2)
    def add_comment(self):
        if self.ticket_id:
            self.client.post(
                f"/api/v1/tickets/{self.ticket_id}/comments",
                json={"author": "load-tester", "body": "Load test comment"},
                name="/api/v1/tickets/{id}/comments [POST]",
            )

    @task(1)
    def update_status(self):
        if self.ticket_id:
            self.client.patch(
                f"/api/v1/tickets/{self.ticket_id}",
                json={"status": random.choice(["open", "in_progress", "resolved"])},
                name="/api/v1/tickets/{id} [PATCH]",
            )

    @task(3)
    def health_check(self):
        self.client.get("/health", name="/health")


class TicketDeskUser(HttpUser):
    """Simulates a single concurrent user."""
    tasks = [TicketBehavior]
    wait_time = between(1, 3)   # seconds between requests
