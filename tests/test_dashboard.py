from datetime import date

from app.models import Application, ApplicationStatus


def test_dashboard_returns_200(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Dashboard" in response.text


def test_dashboard_contains_stat_cards(client):
    response = client.get("/")
    html = response.text
    assert "Total Applications" in html
    assert "Active" in html
    assert "Ghosted" in html
    assert "Interviews Scheduled" in html


def test_dashboard_contains_new_application_button(client):
    response = client.get("/")
    assert "/applications/new" in response.text
    assert "New Application" in response.text


def test_dashboard_stats_reflect_data(client, db):
    # Add some applications with various statuses
    apps = [
        Application(company="A", role="Dev", status=ApplicationStatus.APPLIED),
        Application(company="B", role="Dev", status=ApplicationStatus.INTERVIEWING),
        Application(company="C", role="Dev", status=ApplicationStatus.GHOSTED),
        Application(company="D", role="Dev", status=ApplicationStatus.DRAFT),
        Application(company="E", role="Dev", status=ApplicationStatus.REPLIED),
    ]
    for a in apps:
        db.add(a)
    db.commit()

    response = client.get("/")
    html = response.text

    # Total: 5, Active: 3 (applied + interviewing + replied), Ghosted: 1, Interviews: 1
    assert ">5<" in html  # total
    assert ">3<" in html  # active
    assert ">1<" in html  # ghosted (and interviews, both are 1)


def test_dashboard_sidebar_links(client):
    response = client.get("/")
    html = response.text
    assert 'href="/"' in html
    assert 'href="/applications"' in html
    assert 'href="/cv-builder"' in html
    assert 'href="/cover-letters"' in html
    assert 'href="/settings"' in html
