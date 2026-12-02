-- Reference query only. The Python backend builds this same JSON shape.
-- Run manually if you want to verify the seeded row in psql.

SELECT json_build_object(
    'data', json_build_object(
        'bal', bal::text,
        'user', json_build_object(
            'firstName', '',
            'id', '',
            'lastName', ''
        ),
        'notifications', json_build_object(
            'incoming_count', 0,
            'outgoing_count', json_build_object(
                'outgoing_payments_count', 0,
                'outgoing_requests_count', 0
            )
        )
    )
) AS response_json
FROM mywallet.wallets
WHERE account_id = 'ACC-001';
