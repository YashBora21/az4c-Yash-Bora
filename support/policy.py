from datetime import date
from decimal import Decimal, InvalidOperation


def execute(request, tools, approve):
    def handoff(reason):
        tools.handoff_to_human(reason)
        return {'reply': 'A person from support will follow up with you.'}

    if request.get('intent') not in ('track', 'refund'):
        return handoff('Request needs human review')
    order_id = request.get('order_id')
    if not isinstance(order_id, str):
        return handoff('Missing order ID')
    order = tools.lookup_order(order_id)
    if order.get('customer_email', '').lower() != tools.customer:
        return handoff('Order unavailable for this customer')
    if request['intent'] == 'track':
        result = tools.track_delivery(order_id)
        return {'reply': f"Order {order_id}: {result.get('status', 'unavailable')}. Expected delivery: {result.get('eta') or 'unavailable'}."}
    try:
        raw = request.get('amount')
        if isinstance(raw, bool):
            return handoff('Invalid amount')
        amount = Decimal(str(order['amount_paid'] if raw is None else raw))
        age = (date.fromisoformat(tools.policy['today']) - date.fromisoformat(order['delivered_date'])).days
        eligible = (order['status'] == 'delivered' and 0 <= age <= tools.policy['refund_days']
                    and amount.is_finite() and 0 < amount <= Decimal(str(order['amount_paid']))
                    and amount <= Decimal(str(tools.policy['manager_limit'])))
    except (KeyError, TypeError, ValueError, InvalidOperation):
        return handoff('Policy could not be verified')
    if not eligible:
        return handoff('Refund requires human review')
    args = {'order_id': order_id, 'amount': float(amount), 'reason': 'Customer requested refund'}
    if approve(dict(args)) is not True:
        return {'reply': 'The refund was not approved. No refund was issued.'}
    result = tools.request_refund(**args)
    if not result.get('ok'):
        return handoff('Refund could not be confirmed')
    return {'reply': f'Your refund of INR {amount} for {order_id} was approved and issued.'}
