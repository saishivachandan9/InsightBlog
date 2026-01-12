# A script to initialize Grafana with a pre-configured dashboard for the BlogApp
import requests
import json
import time
import sys

def wait_for_grafana():
    print("Waiting for Grafana to start...")
    retries = 30
    while retries > 0:
        try:
            response = requests.get("http://localhost:3000/api/health")
            if response.status_code == 200:
                print("Grafana is ready!")
                return True
        except requests.exceptions.RequestException:
            pass
        retries -= 1
        time.sleep(2)
    return False

def setup_datasource():
    print("Setting up Loki data source...")
    headers = {
        "Content-Type": "application/json",
        "Authorization": "Basic YWRtaW46YWRtaW4="  # admin:admin in base64
    }
    datasource = {
        "name": "Loki",
        "type": "loki",
        "url": "http://loki:3100",
        "access": "proxy",
        "basicAuth": False,
        "isDefault": True
    }
    response = requests.post(
        "http://localhost:3000/api/datasources",
        headers=headers,
        json=datasource
    )
    if response.status_code in [200, 409]:  # 409 means datasource already exists
        print("Loki data source configured successfully!")
    else:
        print(f"Failed to create data source: {response.text}")

def create_dashboard():
    print("Creating BlogApp Monitoring Dashboard...")
    headers = {
        "Content-Type": "application/json",
        "Authorization": "Basic YWRtaW46YWRtaW4="
    }
    
    dashboard = {
        "dashboard": {
            "id": None,
            "uid": "blogapp-monitoring",
            "title": "BlogApp Monitoring Dashboard",
            "tags": ["blogapp", "monitoring"],
            "timezone": "browser",
            "schemaVersion": 16,
            "version": 0,
            "refresh": "10s",
            "panels": [
                # Header Row - Summary Stats
                {
                    "id": 1,
                    "title": "Total Requests (Last 24h)",
                    "type": "stat",
                    "gridPos": {"h": 4, "w": 6, "x": 0, "y": 0},
                    "datasource": {"type": "loki", "uid": "1"},
                    "targets": [{
                        "expr": 'sum(count_over_time({job="blogapp"}[24h]))',
                        "refId": "A"
                    }],
                    "options": {
                        "colorMode": "background",
                        "graphMode": "area"
                    }
                },
                {
                    "id": 2,
                    "title": "Error Rate (Last 15m)",
                    "type": "stat",
                    "gridPos": {"h": 4, "w": 6, "x": 6, "y": 0},
                    "datasource": {"type": "loki", "uid": "1"},
                    "targets": [{
                        "expr": 'sum(rate({job="blogapp"} |~ "ERROR|error" [15m]))',
                        "refId": "A"
                    }],
                    "options": {
                        "colorMode": "background",
                        "graphMode": "area",
                        "color": {"mode": "thresholds"},
                        "thresholds": {
                            "mode": "absolute",
                            "steps": [
                                {"color": "green", "value": None},
                                {"color": "yellow", "value": 0.1},
                                {"color": "red", "value": 1}
                            ]
                        }
                    }
                },
                {
                    "id": 3,
                    "title": "Active Blog Posts",
                    "type": "stat",
                    "gridPos": {"h": 4, "w": 6, "x": 12, "y": 0},
                    "datasource": {"type": "loki", "uid": "1"},
                    "targets": [{
                        "expr": 'sum(count_over_time({job="blogapp"} |~ "POST /blogs" [24h]))',
                        "refId": "A"
                    }]
                },
                # Main Graphs Row
                {
                    "id": 4,
                    "title": "Request Rate Over Time",
                    "type": "timeseries",
                    "gridPos": {"h": 8, "w": 12, "x": 0, "y": 4},
                    "datasource": {"type": "loki", "uid": "1"},
                    "targets": [{
                        "expr": 'rate({job="blogapp"}[5m])',
                        "refId": "A",
                        "legendFormat": "Requests/sec"
                    }],
                    "options": {
                        "tooltip": {"mode": "multi"},
                        "legend": {"show": True}
                    }
                },
                {
                    "id": 5,
                    "title": "Blog Operations",
                    "type": "timeseries",
                    "gridPos": {"h": 8, "w": 12, "x": 12, "y": 4},
                    "datasource": {"type": "loki", "uid": "1"},
                    "targets": [
                        {
                            "expr": 'rate({job="blogapp"} |~ "POST /blogs" [5m])',
                            "refId": "A",
                            "legendFormat": "Create"
                        },
                        {
                            "expr": 'rate({job="blogapp"} |~ "PUT /blogs" [5m])',
                            "refId": "B",
                            "legendFormat": "Update"
                        },
                        {
                            "expr": 'rate({job="blogapp"} |~ "DELETE /blogs" [5m])',
                            "refId": "C",
                            "legendFormat": "Delete"
                        }
                    ]
                },
                # Logs Section
                {
                    "id": 6,
                    "title": "Recent Error Logs",
                    "type": "logs",
                    "gridPos": {"h": 8, "w": 24, "x": 0, "y": 12},
                    "datasource": {"type": "loki", "uid": "1"},
                    "targets": [{
                        "expr": '{job="blogapp"} |~ "ERROR|error"',
                        "refId": "A"
                    }],
                    "options": {
                        "showTime": True,
                        "sortOrder": "Descending"
                    }
                },
                {
                    "id": 7,
                    "title": "Blog Activity Log",
                    "type": "logs",
                    "gridPos": {"h": 8, "w": 24, "x": 0, "y": 20},
                    "datasource": {"type": "loki", "uid": "1"},
                    "targets": [{
                        "expr": '{job="blogapp"} |~ "POST /blogs|PUT /blogs|DELETE /blogs"',
                        "refId": "A"
                    }],
                    "options": {
                        "showTime": True,
                        "sortOrder": "Descending"
                    }
                }
            ]
        },
        "folderId": 0,
        "overwrite": True
    }
    
    response = requests.post(
        "http://localhost:3000/api/dashboards/db",
        headers=headers,
        json=dashboard
    )
    if response.status_code == 200:
        print("Dashboard created successfully!")
        dashboard_url = json.loads(response.text)['url']
        print(f"Dashboard URL: http://localhost:3000{dashboard_url}")
    else:
        print(f"Failed to create dashboard: {response.text}")

def main():
    if not wait_for_grafana():
        print("Error: Grafana did not start in time")
        sys.exit(1)
    
    setup_datasource()
    create_dashboard()
    
    print("\nSetup complete! You can now access:")
    print("- BlogApp: http://localhost:5000")
    print("- Grafana: http://localhost:3000")
    print("  Username: admin")
    print("  Password: admin")
    print("\nThe new monitoring dashboard includes:")
    print("- Request rate monitoring")
    print("- Error rate tracking")
    print("- Blog post activity metrics")
    print("- Real-time log viewing")
    print("- Operation statistics (CREATE/UPDATE/DELETE)")

if __name__ == "__main__":
    main()