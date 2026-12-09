"""The deferred items that a task touches (task TASK-267; specification 7 revision 27 section 3; specification 6
revision 11 section 5; working record DEF-0158). One pure function over the events of a log and the patterns of a
contract's write_set.paths. It reads no file, writes nothing and appends nothing, and it uses the item reader and
resume_check."""

from aieos_bootstrap import deferred_items, resume_check


def touched(events, patterns):
    """The open deferred items that one of the patterns touches, in the log's order of the openings.

    ``events`` are the log's events as mappings, in log order (deferred_items.read_items reads them). ``patterns`` is a
    list of strs, the contract's write_set.paths. An item is touched when the reader gives it as open (an accepted
    limit, a closed and a dropped item are not) and at least one string of the ``paths`` of its opening record meets a
    pattern by resume_check.matches. Returns a list of {id, title, resolve_in, blocks_release, paths} where paths are
    the item's strings that met a pattern, in the opening's order. An open item that blocks no release is listed too.

    Raises ValueError when ``patterns`` is not a list of strs, or when an open item's ``paths`` is not a list of
    non-empty strs: resume_check.matches takes a non-str for a path that meets everything, so such a value must be
    refused and not read as a touch."""
    if not (isinstance(patterns, list) and all(isinstance(p, str) for p in patterns)):
        raise ValueError('the patterns are not a list of strs')
    found = []
    for item_id, entry in deferred_items.read_items(events)['items'].items():
        if entry['state'] != 'open':
            continue
        opening = entry['opening']
        paths = opening.get('paths')
        if not (isinstance(paths, list) and all(isinstance(p, str) and p != '' for p in paths)):
            raise ValueError('the paths of %s are not a list of non-empty strs' % item_id)
        met = [p for p in paths if any(resume_check.matches(q, p) for q in patterns)]
        if met:
            found.append({'id': item_id, 'title': opening['title'], 'resolve_in': opening['resolve_in'],
                          'blocks_release': opening['blocks_release'], 'paths': met})
    return found
