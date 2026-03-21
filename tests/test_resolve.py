"""Tests for pathmerge.resolve_file function."""

import pytest
import pathmerge
import yaml
from pathlib import Path

TEST_DIR = Path(__file__).parent


def load_testcases():
    """Load test cases from testcases.yaml."""
    with open(TEST_DIR / 'testcases.yaml', 'r') as f:
        return yaml.safe_load(f)


def cases():
    """Get test cases for parametrization."""
    tcs = load_testcases()
    return [(tc['in'], tc['out']) for tc in tcs.values()]


def case_ids():
    """Get test case IDs."""
    tcs = load_testcases()
    return list(tcs.keys())


@pytest.mark.parametrize('cin,cout', cases(), ids=case_ids())
def test_resolve_file(cin, cout):
    """Test file resolution with various scenarios."""
    def load(file: str):
        return cin[file]

    out = pathmerge.resolve_file('test.yaml', load)
    assert out == cout


def test_resolve_file_with_missing_reference():
    """Test that missing references raise an error."""
    test_data = {
        'test.yaml': {
            'node': {
                'value': '$.missing.path'
            }
        }
    }

    def load(file: str):
        return test_data[file]

    with pytest.raises(pathmerge.Error):
        pathmerge.resolve_file('test.yaml', load)


def test_resolve_file_with_include_conflict():
    """Test that include name conflicts are detected."""
    test_data = {
        'test.yaml': {
            '$include': {
                'duplicate': 'sub.yaml'
            },
            'duplicate': 'original'
        },
        'sub.yaml': {
            'value': 'included'
        }
    }

    def load(file: str):
        return test_data[file]

    with pytest.raises(pathmerge.Error):
        pathmerge.resolve_file('test.yaml', load)
