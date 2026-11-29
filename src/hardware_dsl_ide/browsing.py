"""IDE read-only projections; no changes to the domain repository contract."""
from .registry import RegistryError


def browse(registry, catalog_id, *, kind, category=None, q='', offset=0, limit=20,
           model_id=None, snapshot=None):
    repo, ids, revision, digest = registry.catalog_index(catalog_id)
    if snapshot is not None and snapshot != digest:
        raise RegistryError('IDE_SNAPSHOT_CHANGED', 409)
    result = dict(apiVersion=1, catalogId=catalog_id, catalogRevision=revision, snapshot=digest)
    if kind == 'categories':
        counts = {}
        for id_ in ids:
            name = repo.get_model(id_).category
            counts[name] = counts.get(name, 0) + 1
        result['categories'] = [dict(name=c.name, description=c.description, modelCount=counts.get(c.name, 0))
                                for c in sorted(repo.categories(), key=lambda c: c.name)]
    elif kind == 'model':
        model = repo.get_model(model_id)
        if model is None:
            raise RegistryError('IDE_MODEL_NOT_FOUND', 404)
        result['model'] = model
    else:
        if category is not None and repo.get_category(category) is None:
            raise RegistryError('IDE_CATEGORY_NOT_FOUND', 404)
        found = []
        for id_ in ids:
            model = repo.get_model(id_)
            if category is not None and model.category != category:
                continue
            if q.casefold() not in '\n'.join((model.id, model.name, model.manufacturer or '')).casefold():
                continue
            found.append(model)
        page = found[offset:offset+limit]
        result.update(total=len(found), offset=offset, limit=limit,
                      nextOffset=offset+limit if offset+limit < len(found) else None,
                      models=[dict(id=m.id, name=m.name, category=m.category, manufacturer=m.manufacturer) for m in page])
    return result


def profile_description(registry, profile_id, category=None):
    schemas, units = registry.describe_profile(profile_id)
    if category is not None and schemas.get(category) is None:
        raise RegistryError('IDE_CATEGORY_NOT_FOUND', 404)
    categories = schemas.categories if category is None else {category: schemas.get(category)}
    return dict(apiVersion=1, typeProfileId=profile_id, categories=categories,
                units=tuple(units.units.values()), canonical=units.canonical)
