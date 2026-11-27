import pytest

from app import create_app
from app.extensions import db
from app.models import User


@pytest.fixture
def app():
    app = create_app("testing")
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def make_user(phone="+998901112233", role="user", name="Malika", password="parol1234"):
    user = User(name=name, phone=phone, role=role)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return user


def login(client, phone="901112233", password="parol1234"):
    return client.post("/kirish/", data={"phone": phone, "password": password})


@pytest.fixture
def user(app):
    return make_user()


@pytest.fixture
def admin(app):
    return make_user(phone="+998909998877", role="admin", name="Admin")
