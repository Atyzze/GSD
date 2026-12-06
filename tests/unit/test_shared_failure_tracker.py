from graph_scale_dynamics.operations import failures, step_parts, ticks, focus


def test_shared_occurrences_preserve_independent_counts_and_history():
    active, history = {}, {}
    tracker = failures.FailureTracker(active, history, counts='parts')
    first = tracker.record('one', ValueError('bad'))
    tracker.record('two', TypeError('bad'))
    assert tracker.record('one', ValueError('again'))['since'] == first['since']
    assert active['one']['times'] == 2 and active['two']['times'] == 1
    assert tracker.clear('one') and list(active) == ['two']
    assert history['times'] == 3 and history['parts'] == {'one': 2, 'two': 1}


def test_whole_focus_history_is_only_promoted_when_recovered():
    class Repo:
        flags = {}
        def get_flag(self, key, default):
            return self.flags.get(key, default)
        def set_flag(self, key, value):
            self.flags[key] = value
    repo = Repo()
    focus.failed(repo, ValueError('one'))
    focus.failed(repo, ValueError('two'))
    assert focus.failing(repo)['times'] == 2 and focus.failed_before(repo) is None
    focus.passed(repo)
    assert focus.failing(repo) is None and focus.failed_before(repo)['times'] == 2
    focus.failed(repo, RuntimeError('three'))
    focus.passed(repo)
    assert focus.failed_before(repo)['times'] == 3
