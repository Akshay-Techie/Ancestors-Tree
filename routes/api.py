"""REST API for persons and relationships."""
from flask import Blueprint, request, jsonify
from models import db, Person, Relationship

bp = Blueprint('api', __name__)


@bp.route('/persons', methods=['GET'])
def list_persons():
    birth_from = request.args.get('birth_from', type=int)
    birth_to = request.args.get('birth_to', type=int)
    q = Person.query
    if birth_from is not None:
        q = q.filter(Person.birth_year >= birth_from)
    if birth_to is not None:
        q = q.filter(Person.birth_year <= birth_to)
    persons = q.order_by(Person.birth_year.asc().nullslast(), Person.name).all()
    return jsonify([p.to_dict() for p in persons])


@bp.route('/persons/<int:person_id>', methods=['GET'])
def get_person(person_id):
    person = Person.query.get_or_404(person_id)
    data = person.to_dict()
    rels = []
    for r in person.relationships_from:
        rels.append({'direction': 'from', **r.to_dict()})
    for r in person.relationships_to:
        rels.append({'direction': 'to', 'person_id': r.person_id, 'related_person_id': r.related_person_id,
                     'relation_type': r.relation_type, 'notes': r.notes, 'related_name': r.person.name})
    data['relationships'] = rels
    if person.father:
        data['father_name'] = person.father.name
    if person.mother:
        data['mother_name'] = person.mother.name
    return jsonify(data)


@bp.route('/persons', methods=['POST'])
def create_person():
    data = request.get_json() or {}
    person = Person(
        name=data.get('name', '').strip() or None,
        father_id=data.get('father_id') or None,
        mother_id=data.get('mother_id') or None,
        birth_year=data.get('birth_year') or None,
        death_year=data.get('death_year') or None,
        gender=data.get('gender') or None,
        place_of_birth=(data.get('place_of_birth') or '').strip() or None,
        place_of_death=(data.get('place_of_death') or '').strip() or None,
        notes=(data.get('notes') or '').strip() or None,
        photo_url=(data.get('photo_url') or '').strip() or None,
    )
    if not person.name:
        return jsonify({'error': 'Name is required'}), 400
    db.session.add(person)
    db.session.commit()
    return jsonify(person.to_dict()), 201


@bp.route('/persons/<int:person_id>', methods=['PUT'])
def update_person(person_id):
    person = Person.query.get_or_404(person_id)
    data = request.get_json() or {}
    person.name = data.get('name', person.name) or person.name
    person.father_id = data.get('father_id', person.father_id)
    person.mother_id = data.get('mother_id', person.mother_id)
    person.birth_year = data.get('birth_year', person.birth_year)
    person.death_year = data.get('death_year', person.death_year)
    person.gender = data.get('gender', person.gender)
    person.place_of_birth = (data.get('place_of_birth') or '').strip() or None
    person.place_of_death = (data.get('place_of_death') or '').strip() or None
    person.notes = (data.get('notes') or '').strip() or None
    person.photo_url = (data.get('photo_url') or '').strip() or None
    db.session.commit()
    return jsonify(person.to_dict())


@bp.route('/persons/<int:person_id>', methods=['DELETE'])
def delete_person(person_id):
    person = Person.query.get_or_404(person_id)
    db.session.delete(person)
    db.session.commit()
    return '', 204


@bp.route('/persons/<int:person_id>/relationships', methods=['GET'])
def list_relationships(person_id):
    person = Person.query.get_or_404(person_id)
    rels = []
    for r in person.relationships_from:
        rels.append({**r.to_dict(), 'direction': 'from'})
    for r in person.relationships_to:
        rels.append({
            'id': r.id, 'person_id': r.person_id, 'related_person_id': r.related_person_id,
            'relation_type': r.relation_type, 'notes': r.notes,
            'related_name': r.person.name, 'direction': 'to'
        })
    return jsonify(rels)


@bp.route('/persons/<int:person_id>/relationships', methods=['POST'])
def create_relationship(person_id):
    person = Person.query.get_or_404(person_id)
    data = request.get_json() or {}
    related_id = data.get('related_person_id')
    rel_type = (data.get('relation_type') or '').strip()
    if not related_id or not rel_type:
        return jsonify({'error': 'related_person_id and relation_type required'}), 400
    if related_id == person_id:
        return jsonify({'error': 'Cannot relate person to themselves'}), 400
    related = Person.query.get(related_id)
    if not related:
        return jsonify({'error': 'Related person not found'}), 404
    rel = Relationship(person_id=person_id, related_person_id=related_id, relation_type=rel_type,
                       notes=(data.get('notes') or '').strip() or None)
    db.session.add(rel)
    db.session.commit()
    return jsonify(rel.to_dict()), 201


@bp.route('/relationships/<int:rel_id>', methods=['DELETE'])
def delete_relationship(rel_id):
    rel = Relationship.query.get_or_404(rel_id)
    db.session.delete(rel)
    db.session.commit()
    return '', 204


@bp.route('/stats/lifespan', methods=['GET'])
def stats_lifespan():
    persons = Person.query.filter(
        Person.birth_year.isnot(None),
        Person.death_year.isnot(None)
    ).order_by(Person.birth_year).all()
    return jsonify([{
        'id': p.id,
        'name': p.name,
        'birth_year': p.birth_year,
        'death_year': p.death_year,
        'lifespan_years': p.lifespan_years,
    } for p in persons])


@bp.route('/stats/summary', methods=['GET'])
def stats_summary():
    total = Person.query.count()
    with_dates = Person.query.filter(
        Person.birth_year.isnot(None),
        Person.death_year.isnot(None)
    ).count()
    return jsonify({
        'total_persons': total,
        'with_lifespan': with_dates,
        'relationships_count': Relationship.query.count(),
    })


@bp.route('/tree', methods=['GET'])
def tree_data():
    persons = Person.query.all()
    nodes = [p.to_dict() for p in persons]
    edges = []
    for p in persons:
        if p.father_id:
            edges.append({'from': p.father_id, 'to': p.id, 'label': 'father'})
        if p.mother_id:
            edges.append({'from': p.mother_id, 'to': p.id, 'label': 'mother'})
    return jsonify({'nodes': nodes, 'edges': edges})
