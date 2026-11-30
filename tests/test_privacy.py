from app.privacy import before_send


def test_scrub_preserves_diagnostics_and_business_data():
    event = before_send({'user': {'email': 'private@example.com'},
                         'request': {'url': 'https://user:pass@example.com/orders?token=secret#private',
                                     'data': {'card': 'secret'}, 'headers': {'Authorization': 'secret'}},
                         'exception': {'values':[{'value':'private@example.com Bearer secret',
                                                  'stacktrace':{'frames':[{'function':'checkout', 'vars':{'secret':'x'}}]}}]},
                         'spans':[{'op':'checkout.submit', 'data':{'business.value_cents':2500}}],
                         'contexts':{'trace':{'trace_id':'abc'}}}, {})
    assert event['request'] == {'url':'https://example.com/orders'}
    assert 'user' not in event
    error = event['exception']['values'][0]
    assert error['value'] == '[email] [credential]'
    assert error['stacktrace']['frames'] == [{'function':'checkout'}]
    assert event['spans'][0]['data']['business.value_cents'] == 2500
    assert event['contexts']['trace']['trace_id'] == 'abc'
