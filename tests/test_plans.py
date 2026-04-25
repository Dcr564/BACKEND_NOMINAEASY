import pytest

from app.business.plans import resolve_plan_limits, try_resolve_plan_limits


def test_plan_limits_strict():
    assert resolve_plan_limits("basic") == 10
    assert resolve_plan_limits("pro") == 50


def test_plan_limits_strict_unknown_raises():
    with pytest.raises(ValueError):
        resolve_plan_limits("unknown")


def test_plan_limits_safe():
    assert try_resolve_plan_limits("basic") == 10
    assert try_resolve_plan_limits("pro") == 50


def test_plan_limits_safe_unknown():
    assert try_resolve_plan_limits("unknown") == 0


def test_plan_limits_safe_none():
    assert try_resolve_plan_limits(None) == 0