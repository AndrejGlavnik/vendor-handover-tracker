from datetime import date
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vendor_handover_tracker import evaluate_handover


def test_handover_tracker_flags_owner_access_and_overdue_risks():
    items = pd.read_csv(ROOT / "data" / "handover_items.csv")
    codes = {finding.code for finding in evaluate_handover(items, date(2026, 5, 27))}

    assert "missing_internal_owner" in codes
    assert "open_access_gap" in codes
    assert "overdue_open_item" in codes
    assert "missing_next_action" in codes
