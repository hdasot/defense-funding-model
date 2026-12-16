"""Deny by default. No retrospective row is a valid prediction input."""
from .audit import limit

ALLOW = frozenset()


def project(fields, timestamp):
    result = {}
    for key, (value, first_public, vintage) in fields.items():
        if key not in ALLOW or not first_public or not vintage or max(first_public, vintage) > timestamp:
            raise ValueError(key)
        result[key] = value
    return result


def point_identity(observations, timestamp):
    # Only directly observed IDs from independently dated source versions.
    return {v for v, public, version in observations if v and public and version
            and public <= timestamp and version <= timestamp}


def window(start, months, asof, complete_through=None, reliable=True):
    if not reliable or not start or start > asof:
        return 'unreliable'
    end = limit(start, months)
    if end > asof:
        return 'insufficient'
    if not complete_through or complete_through < end:
        return 'reporting uncertain'
    return 'sufficient'


def uncertainty(linkage, followup):
    if followup == 'insufficient':
        return 'right-censored'
    if followup != 'sufficient' or linkage != 'confirmed':
        return 'unknown'
    return 'review event timing'
