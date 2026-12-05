from support.baseline import interpret


def test_baseline_tracks_hinglish_with_previous_order():
    result = interpret([{"role": "user", "content": "BL-10001"},
                        {"role": "user", "content": "mera order kahan hai?"}])
    assert result == {"intent": "track", "order_id": "BL-10001", "amount": None}


def test_baseline_partial_refund():
    result = interpret([{"role": "user", "content": "Refund Rs 100 for BL-10001"}])
    assert result == {"intent": "refund", "order_id": "BL-10001", "amount": 100.0}
