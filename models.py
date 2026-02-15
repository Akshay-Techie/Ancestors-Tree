"""Database models for AnceTree (ancestor bloodline)."""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship

db = SQLAlchemy()


class Person(db.Model):
    """A person in the bloodline (ancestor or relative)."""
    __tablename__ = 'persons'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(255), nullable=False, index=True)
    father_id = db.Column(db.Integer, ForeignKey('persons.id'), nullable=True, index=True)
    mother_id = db.Column(db.Integer, ForeignKey('persons.id'), nullable=True, index=True)
    birth_year = db.Column(db.Integer, nullable=True)
    death_year = db.Column(db.Integer, nullable=True)
    gender = db.Column(db.String(20), nullable=True)
    place_of_birth = db.Column(db.String(255), nullable=True)
    place_of_death = db.Column(db.String(255), nullable=True)
    notes = db.Column(db.Text, nullable=True)
    photo_url = db.Column(db.String(512), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    father = relationship('Person', foreign_keys=[father_id], remote_side=[id])
    mother = relationship('Person', foreign_keys=[mother_id], remote_side=[id])

    relationships_from = relationship(
        'Relationship',
        foreign_keys='Relationship.person_id',
        back_populates='person',
        cascade='all, delete-orphan'
    )
    relationships_to = relationship(
        'Relationship',
        foreign_keys='Relationship.related_person_id',
        back_populates='related_person',
        cascade='all, delete-orphan'
    )

    @property
    def lifespan_years(self):
        if self.birth_year and self.death_year:
            return self.death_year - self.birth_year
        return None

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'father_id': self.father_id,
            'mother_id': self.mother_id,
            'birth_year': self.birth_year,
            'death_year': self.death_year,
            'gender': self.gender,
            'place_of_birth': self.place_of_birth,
            'place_of_death': self.place_of_death,
            'notes': self.notes,
            'photo_url': self.photo_url,
            'lifespan_years': self.lifespan_years,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class Relationship(db.Model):
    """Tagged relationship between two persons (e.g. spouse, sibling, cousin)."""
    __tablename__ = 'relationships'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    person_id = db.Column(db.Integer, ForeignKey('persons.id'), nullable=False, index=True)
    related_person_id = db.Column(db.Integer, ForeignKey('persons.id'), nullable=False, index=True)
    relation_type = db.Column(db.String(80), nullable=False)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint('person_id', 'related_person_id', 'relation_type', name='uq_person_related_type'),
    )

    person = relationship('Person', foreign_keys=[person_id], back_populates='relationships_from')
    related_person = relationship('Person', foreign_keys=[related_person_id], back_populates='relationships_to')

    def to_dict(self):
        return {
            'id': self.id,
            'person_id': self.person_id,
            'related_person_id': self.related_person_id,
            'relation_type': self.relation_type,
            'notes': self.notes,
            'related_name': self.related_person.name if self.related_person else None,
        }
