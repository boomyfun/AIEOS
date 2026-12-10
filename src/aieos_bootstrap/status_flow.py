"""The flow lines of `aieos status` (task TASK-276; DEF-0158 task (iii); specification 7 section 3, "The flow limit";
specification 2 section 7). One pure function over the events of a log and a callable that gives the limit. It reads no
file, no clock and no environment, starts no process, writes nothing, never raises and imports only deferred_flow.

flow_lines(events, read_limit) gives a list of str, each one line without its newline:
- with no accepted task in events: [] and read_limit is not called (nothing is printed about the flow);
- the limit is read_limit(), a mapping of exactly flow_limit.RESULT_KEYS: result, batch, max_rise and findings; one
  that is not a dict of those four keys, with a result in set, default, error or refused, a list as findings, and
  batch and max_rise of type int, gives "flow: not computed (the limit answer is out of form)"; an exception of
  read_limit is the finding "entry: <type name>" with the defaults (batch 5, max_rise 0, as flow_limit's);
- otherwise deferred_flow.flow(events, batch, max_rise) is computed, and the lines come in this order:
  "flow: limit exceeded (rise R in the last batch of B accepted tasks, limit L)" when exceeded (specification 7
  section 3's own wording); "flow: so far (rise R in A of the B accepted tasks of the current batch, limit L; not
  counted as exceeded)" when the acceptances after the last complete batch are not none; and, when the result is error
  or refused, one "flow: finding: <text> (the defaults are used: batch B, max_rise L)" per str finding;
- a ValueError of deferred_flow.flow gives "flow: not computed (<its message>)", and any other exception "flow: not
  computed (a step raised <type name>)".
A complete batch that is not exceeded gives no line.
"""

from aieos_bootstrap import deferred_flow

DEFAULT_BATCH = 5
DEFAULT_MAX_RISE = 0

_KEYS = {'result', 'batch', 'max_rise', 'findings'}
_RESULTS = ('set', 'default', 'error', 'refused')


def _in_form(limit):
    return (type(limit) is dict and set(limit) == _KEYS and type(limit['result']) is str
            and limit['result'] in _RESULTS and type(limit['findings']) is list
            and type(limit['batch']) is int and type(limit['max_rise']) is int)


def _lines(events, read_limit):
    # batch 1 is only a way to count the accepted tasks; no limit is applied to this first call
    if deferred_flow.flow(events, 1, 0)['accepted_tasks'] == 0:
        return []
    try:
        limit = read_limit()
    except Exception as exc:
        limit = {'result': 'error', 'batch': DEFAULT_BATCH, 'max_rise': DEFAULT_MAX_RISE,
                 'findings': ['entry: ' + type(exc).__name__]}
    if not _in_form(limit):
        return ['flow: not computed (the limit answer is out of form)']
    batch, max_rise = limit['batch'], limit['max_rise']
    got = deferred_flow.flow(events, batch, max_rise)
    lines = []
    if got['exceeded']:
        lines.append('flow: limit exceeded (rise %d in the last batch of %d accepted tasks, limit %d)'
                     % (got['last_complete']['rise'], batch, max_rise))
    if got['so_far'] is not None:
        lines.append('flow: so far (rise %d in %d of the %d accepted tasks of the current batch, limit %d; '
                     'not counted as exceeded)' % (got['so_far']['rise'], got['so_far']['accepted_tasks'], batch,
                                                   max_rise))
    if limit['result'] in ('error', 'refused'):
        lines += ['flow: finding: %s (the defaults are used: batch %d, max_rise %d)' % (text, batch, max_rise)
                  for text in limit['findings'] if type(text) is str]
    return lines


def flow_lines(events, read_limit):
    """The flow lines for the events of a log (see the module docstring). Never raises an Exception."""
    try:
        return _lines(events, read_limit)
    except ValueError as exc:
        return ['flow: not computed (%s)' % exc]
    except Exception as exc:
        return ['flow: not computed (a step raised %s)' % type(exc).__name__]
