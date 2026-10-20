"""Fail-closed evaluator: missing/error hard-criterion input must trigger under both semantics."""
import pytest

from inquiryon_amp_core import run_eval_policy


def _policy(sem, evaluator, tool='t', action='a'):
    return {'action_governance': {'criteria': [{
        'criterion_id': 'c1', 'tool': tool, 'action': action, 'hardness': 'hard',
        'condition_semantics': sem, 'evaluator': evaluator}]}}


def _boom(criterion, params):
    raise RuntimeError('llm down')


@pytest.mark.parametrize('sem', ['block_when', 'allow_when'])
@pytest.mark.parametrize('llm', [None, _boom])
def test_llm_unavailable_or_raising_triggers(sem, llm):
    pol = _policy(sem, {'type': 'llm', 'prompt': 'x'})
    r = run_eval_policy(pol, 't', 'a', {}, llm_evaluator=llm)
    assert r['decision'] == 'require_human'


@pytest.mark.parametrize('sem', ['block_when', 'allow_when'])
@pytest.mark.parametrize('llm', [None, _boom])
def test_hybrid_hard_llm_down_triggers(sem, llm):
    pol = _policy(sem, {'type': 'hybrid', 'compute': {'formula': 'amount > 1000'},
                        'llm': {'prompt': 'x'}})
    r = run_eval_policy(pol, 't', 'a', {'amount': 1}, llm_evaluator=llm)
    assert r['decision'] == 'require_human'


def test_hybrid_empty_compute_formula_still_calls_llm():
    calls = []

    def llm(criterion, params):
        calls.append(1)
        return False, 'llm_false'
    pol = _policy('block_when', {'type': 'hybrid', 'compute': {'formula': ''},
                                 'llm': {'prompt': 'x'}})
    r = run_eval_policy(pol, 't', 'a', {}, llm_evaluator=llm)
    assert calls == [1]
    assert r['decision'] == 'allow'
