from sqlalchemy.orm import configure_mappers

from app import models


def test_database_relationships_configure():
    configure_mappers()
