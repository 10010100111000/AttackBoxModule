USE northstar;

INSERT IGNORE INTO inventory (product_id, quantity, reorder_point) VALUES
    (1, 17, 5),
    (2, 12, 4),
    (3, 8, 6),
    (4, 23, 8),
    (5, 45, 12),
    (6, 6, 3);
