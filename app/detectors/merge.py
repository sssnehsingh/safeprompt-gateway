from app.schemas import Entity


def merge_entities(entities: list[Entity]) -> list[Entity]:
    if not entities:
        return []

    sorted_ents = sorted(entities, key=lambda e: (e.start, -(e.end - e.start)))
    kept: list[Entity] = []

    for e in sorted_ents:
        if not kept or e.start >= kept[-1].end:
            kept.append(e)
        elif (e.end - e.start) > (kept[-1].end - kept[-1].start):
            kept[-1] = e

    return kept