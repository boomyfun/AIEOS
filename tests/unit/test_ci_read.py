"""Unit tests of aieos_bootstrap.ci_read (TASK-197). Every call of read_run passes a stand-in connection factory, so no test
touches the network; the default factory's connection is built and inspected, never connected."""
import hashlib
import json
import unittest

from aieos_bootstrap import ci_read

HEAD = 'a' * 40
RUN = 7


def run_answer(**kw):
    base = {'id': RUN, 'head_sha': HEAD, 'head_branch': 'task/TASK-197', 'event': 'push',
            'path': '.github/workflows/aieos-checks.yml', 'run_attempt': 1,
            'status': 'completed', 'conclusion': 'success', 'repository': {'full_name': ci_read.REPOSITORY}, 'extra': 1}
    base.update(kw)
    return base


def job(**kw):
    base = {'id': 9, 'run_id': RUN, 'head_sha': HEAD, 'name': 'checks', 'conclusion': 'success',
            'steps': [{'number': 1, 'name': 'G1 build', 'conclusion': 'success', 'started_at': 'x'}]}
    base.update(kw)
    return base


def jobs_answer(*jobs, **kw):
    base = {'total_count': len(jobs), 'jobs': list(jobs)}
    base.update(kw)
    return base


class Response:
    def __init__(self, status, body):
        self.status, self.body = status, body

    def read(self, amount):
        return self.body[:amount]


class Stand:
    """A stand-in for the connection: it answers the queued (status, body) pairs and records every call."""

    def __init__(self, *answers):
        self.answers = list(answers)
        self.requests = []
        self.closed = 0

    def __call__(self):
        return self

    def request(self, method, path, headers):
        self.requests.append((method, path, headers))

    def getresponse(self):
        status, body = self.answers.pop(0)
        if isinstance(body, BaseException):
            raise body
        return Response(status, body if isinstance(body, bytes) else json.dumps(body).encode('utf-8'))

    def close(self):
        self.closed += 1


def good():
    return Stand((200, run_answer()), (200, jobs_answer(job())))


class Read(unittest.TestCase):
    def test_a_run_and_its_jobs_are_read(self):
        stand = good()
        out = ci_read.read_run(RUN, connect=stand)
        self.assertEqual(out['result'], 'read')
        self.assertIsNone(out['reason'])
        self.assertEqual(set(out['run']),
                         {'id', 'head_sha', 'head_branch', 'event', 'path', 'run_attempt', 'status', 'conclusion'})
        self.assertEqual(out['run']['head_branch'], 'task/TASK-197')
        self.assertEqual(out['jobs'], [{'id': 9, 'name': 'checks', 'conclusion': 'success',
                                        'steps': [{'number': 1, 'name': 'G1 build', 'conclusion': 'success'}]}])
        self.assertEqual(stand.closed, 2)

    def test_two_fixed_get_requests_with_no_sign_in(self):
        stand = good()
        ci_read.read_run(RUN, connect=stand)
        base = '/repos/' + ci_read.REPOSITORY + '/actions/runs/7'
        self.assertEqual([(m, p) for m, p, _ in stand.requests],
                         [('GET', base), ('GET', base + '/jobs?filter=all&per_page=100')])
        for _, _, headers in stand.requests:
            self.assertEqual(set(headers), {'User-Agent', 'Accept'})


class Refusals(unittest.TestCase):
    def reason(self, *answers):
        stand = Stand(*answers)
        out = ci_read.read_run(RUN, connect=stand)
        self.assertEqual((out['result'], out['run'], out['jobs']), ('refused', None, None))
        self.assertEqual(stand.closed, len(stand.requests))
        return out['reason']

    def test_a_wrong_run_id_is_refused_without_a_call(self):
        for bad in (0, -1, True, '7', 7.0, None, 2 ** 63):
            stand = Stand()
            self.assertEqual(ci_read.read_run(bad, connect=stand)['reason'], 'argument', bad)
            self.assertEqual(stand.requests, [])

    def test_every_status_other_than_200_is_refused_and_not_retried(self):
        for status in (201, 204, 301, 302, 307, 401, 403, 404, 429, 500, 503):
            stand = Stand((status, run_answer()))
            self.assertEqual(ci_read.read_run(RUN, connect=stand)['reason'], 'status', status)
            self.assertEqual((len(stand.requests), stand.closed), (1, 1))
        self.assertEqual(self.reason((200, run_answer()), (403, jobs_answer(job()))), 'status')

    def test_a_connection_error_is_refused(self):
        self.assertEqual(self.reason((200, OSError('down'))), 'connect')
        self.assertEqual(self.reason((200, TimeoutError('slow'))), 'connect')

    def test_a_large_answer_is_refused(self):
        self.assertEqual(self.reason((200, b'{' + b' ' * ci_read.LIMIT + b'}')), 'size')

    def test_not_utf8_not_json_a_repeated_key_or_not_an_object_is_refused(self):
        for body in (b'\xff', b'{', b'{"id": 7, "id": 7}'):
            self.assertEqual(self.reason((200, body)), 'json', body)
        self.assertEqual(self.reason((200, [1])), 'form')

    def test_a_run_out_of_form_or_of_another_repository_is_refused(self):
        for kw in ({'id': 8}, {'head_sha': 'A' * 40}, {'head_sha': 'a' * 39}, {'event': ''}, {'path': None},
                   {'head_branch': ''}, {'head_branch': None}, {'head_branch': 7},
                   {'run_attempt': 0}, {'status': None}, {'conclusion': 1}, {'repository': None},
                   {'repository': {'full_name': 'other/other'}}):
            self.assertEqual(self.reason((200, run_answer(**kw))), 'form', kw)

    def test_a_job_of_another_run_or_commit_or_out_of_form_is_refused(self):
        bad = [job(run_id=8), job(head_sha='b' * 40), job(name=''), job(steps=None), job(id=0),
               job(steps=[{'number': 0, 'name': 'x', 'conclusion': None}]), job(steps=['x']), job(conclusion=2)]
        for item in bad:
            self.assertEqual(self.reason((200, run_answer()), (200, jobs_answer(item))), 'form', item)
        self.assertEqual(self.reason((200, run_answer()), (200, jobs_answer(job(), job()))), 'form')
        self.assertEqual(self.reason((200, run_answer()), (200, {'jobs': []})), 'form')

    def test_more_jobs_than_one_page_is_refused(self):
        self.assertEqual(self.reason((200, run_answer()), (200, jobs_answer(job(), total_count=2))), 'pages')
        many = [job(id=i + 1) for i in range(101)]
        self.assertEqual(self.reason((200, run_answer()), (200, jobs_answer(*many))), 'pages')

    def test_a_factory_that_raises_is_refused(self):
        def factory():
            raise OSError('no socket')

        self.assertEqual(ci_read.read_run(RUN, connect=factory)['reason'], 'connect')

    def test_a_job_run_id_of_another_type_is_refused(self):
        self.assertEqual(self.reason((200, run_answer()), (200, jobs_answer(job(run_id=7.0)))), 'form')
        stand = Stand((200, run_answer(id=1)), (200, jobs_answer(job(run_id=True))))
        self.assertEqual(ci_read.read_run(1, connect=stand)['reason'], 'form')
        self.assertEqual(stand.closed, 2)

    def test_a_bool_or_a_float_for_a_number_is_refused(self):
        for kw in ({'run_attempt': True}, {'run_attempt': 1.0}):
            self.assertEqual(self.reason((200, run_answer(**kw))), 'form', kw)
        step = {'name': 'x', 'conclusion': None}
        for item in (job(id=9.0), job(id=True), job(steps=[dict(step, number=1.0)]), job(steps=[dict(step, number=True)])):
            self.assertEqual(self.reason((200, run_answer()), (200, jobs_answer(item))), 'form', item)
        for total in (1.0, True):
            self.assertEqual(self.reason((200, run_answer()), (200, jobs_answer(job(), total_count=total))), 'form', total)

    def test_a_text_that_utf8_cannot_encode_is_refused(self):
        self.assertEqual(self.reason((200, run_answer(head_branch='\ud800'))), 'form')
        step = {'number': 1, 'name': '\udfff', 'conclusion': None}
        for item in (job(name='\ud800'), job(conclusion='\ud800'), job(steps=[step])):
            self.assertEqual(self.reason((200, run_answer()), (200, jobs_answer(item))), 'form', ascii(item))

    def test_nan_infinity_a_very_long_integer_and_deep_nesting_are_refused(self):
        for body in (b'{"extra": NaN}', b'{"extra": Infinity}', b'{"extra": -Infinity}', b'{"id": ' + b'9' * 5000 + b'}',
                     b'[' * 200000):
            self.assertEqual(self.reason((200, body)), 'json', body[:30])

    def test_a_step_number_repeated_in_a_job_is_refused(self):
        step = {'number': 1, 'name': 'a', 'conclusion': 'success'}
        item = job(steps=[step, dict(step, name='b')])
        self.assertEqual(self.reason((200, run_answer()), (200, jobs_answer(item))), 'form')

    def test_a_pending_conclusion_is_kept_as_none(self):
        stand = Stand((200, run_answer(status='in_progress', conclusion=None)),
                      (200, jobs_answer(job(conclusion=None))))
        out = ci_read.read_run(RUN, connect=stand)
        self.assertEqual((out['result'], out['run']['conclusion'], out['jobs'][0]['conclusion']), ('read', None, None))


class Record(unittest.TestCase):
    ANSWER = {'result': 'refused', 'reason': 'status', 'run': None, 'jobs': None}

    def test_the_value_holds_the_run_id_as_text_and_the_four_keys(self):
        self.assertEqual(ci_read.fetch_value(RUN, dict(self.ANSWER)), dict(self.ANSWER, run_id='7'))

    def test_the_record_id_is_the_digest_of_the_stated_json_text(self):
        text = '{"jobs":null,"reason":"status","result":"refused","run":null,"run_id":"7"}'
        self.assertEqual(ci_read.fetch_record_id(ci_read.fetch_value(RUN, dict(self.ANSWER))),
                         'ci-fetch-7-' + hashlib.sha256(text.encode('utf-8')).hexdigest())

    def test_a_non_ascii_name_is_escaped_in_the_digest(self):
        answer = {'result': 'read', 'reason': None, 'run': {'id': 7}, 'jobs': [{'name': 'é'}]}
        text = '{"jobs":[{"name":"\\u00e9"}],"reason":null,"result":"read","run":{"id":7},"run_id":"7"}'
        self.assertEqual(ci_read.fetch_record_id(ci_read.fetch_value(RUN, answer)),
                         'ci-fetch-7-' + hashlib.sha256(text.encode('ascii')).hexdigest())

    def test_equal_values_give_equal_ids_and_another_answer_another_id(self):
        first = ci_read.fetch_record_id(ci_read.fetch_value(RUN, ci_read.read_run(RUN, connect=good())))
        again = ci_read.fetch_record_id(ci_read.fetch_value(RUN, ci_read.read_run(RUN, connect=good())))
        other = ci_read.fetch_record_id(ci_read.fetch_value(RUN, dict(self.ANSWER)))
        self.assertEqual(first, again)
        self.assertNotEqual(first, other)

    def test_a_wrong_run_id_or_answer_raises(self):
        for run_id, answer in ((0, self.ANSWER), (True, self.ANSWER), ('7', self.ANSWER), (RUN, None),
                               (RUN, {'result': 'read'}), (RUN, dict(self.ANSWER, extra=1))):
            with self.assertRaises(ValueError):
                ci_read.fetch_value(run_id, answer)


class Transport(unittest.TestCase):
    def test_the_default_connection_is_https_to_the_fixed_host_and_verifies(self):
        conn = ci_read._connection()
        self.assertEqual((type(conn).__name__, conn.host, conn.port, conn.timeout),
                         ('HTTPSConnection', 'api.github.com', 443, 30))
        self.assertTrue(conn._context.check_hostname)
        self.assertEqual(int(conn._context.verify_mode), 2)  # CERT_REQUIRED


if __name__ == '__main__':
    unittest.main()
