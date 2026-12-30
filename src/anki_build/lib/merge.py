SEPARATOR = ';'


def merge_values(current: str, incoming: str) -> str:
    """Join the `;`-separated items of both values, skipping repeats.

    Items are compared ignoring letter case, but the first spelling is kept as written.
    """
    items = []
    seen = set()
    for value in (current, incoming):
        for item in value.split(SEPARATOR):
            item = item.strip()
            if item and item.casefold() not in seen:
                seen.add(item.casefold())
                items.append(item)
    return f'{SEPARATOR} '.join(items)


def merge_records(records, index_fields, merge_fields):
    """Combine records with the same values in all index fields.

    `records` yields `(record, tags)`. Fields in `merge_fields` are merged with
    `merge_values`; other fields keep the first non-empty value. Tags are united.
    Results come in the order the keys were first seen.
    """
    merged = {}
    for rec, tags in records:
        key = tuple(rec.get(k, '') for k in index_fields)
        if key not in merged:
            merged[key] = (dict(rec), list(tags))
            continue

        target, target_tags = merged[key]
        for k, v in rec.items():
            if k in merge_fields:
                target[k] = merge_values(target.get(k, ''), v)
            elif not target.get(k):
                target[k] = v
        target_tags.extend(t for t in tags if t not in target_tags)

    return list(merged.values())
