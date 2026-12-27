<?php
declare(strict_types=1);

function lab_db(string $profile = 'catalog_read'): PDO
{
    static $connections = [];

    $profiles = [
    'catalog_read' => [
        'LAB_DB_CATALOG_READ_USER', 'LAB_DB_CATALOG_READ_PASSWORD',
        'northstar_catalog_read', 'northstar-catalog-read-74'
    ],
    'catalog_write' => [
        'LAB_DB_CATALOG_WRITE_USER', 'LAB_DB_CATALOG_WRITE_PASSWORD',
        'northstar_catalog_write', 'northstar-catalog-write-74'
    ],
    'sql_lesson' => [
        'LAB_DB_SQL_LESSON_USER', 'LAB_DB_SQL_LESSON_PASSWORD',
        'northstar_sql_lesson', 'northstar-sql-lesson-74'
    ],
    'customer_auth' => [
        'LAB_DB_CUSTOMER_AUTH_USER', 'LAB_DB_CUSTOMER_AUTH_PASSWORD',
        'northstar_customer_auth', 'northstar-customer-auth-74'
    ],
    'customer_orders' => [
        'LAB_DB_CUSTOMER_ORDERS_USER', 'LAB_DB_CUSTOMER_ORDERS_PASSWORD',
        'northstar_customer_orders', 'northstar-customer-orders-74'
    ],
    'order_lookup' => [
        'LAB_DB_ORDER_LOOKUP_USER', 'LAB_DB_ORDER_LOOKUP_PASSWORD',
        'northstar_order_lookup', 'northstar-order-lookup-74'
    ],
    'sales_report' => [
        'LAB_DB_SALES_REPORT_USER', 'LAB_DB_SALES_REPORT_PASSWORD',
        'northstar_sales_report', 'northstar-sales-report-74'
    ],
    'support_submit' => [
        'LAB_DB_SUPPORT_SUBMIT_USER', 'LAB_DB_SUPPORT_SUBMIT_PASSWORD',
        'northstar_support_submit', 'northstar-support-submit-74'
    ],
    'support_review' => [
        'LAB_DB_SUPPORT_REVIEW_USER', 'LAB_DB_SUPPORT_REVIEW_PASSWORD',
        'northstar_support_review', 'northstar-support-review-74'
    ],
    'support_resolve' => [
        'LAB_DB_SUPPORT_RESOLVE_USER', 'LAB_DB_SUPPORT_RESOLVE_PASSWORD',
        'northstar_support_resolve', 'northstar-support-resolve-74'
    ],
    'inventory_write' => [
        'LAB_DB_INVENTORY_WRITE_USER', 'LAB_DB_INVENTORY_WRITE_PASSWORD',
        'northstar_inventory_write', 'northstar-inventory-write-74'
    ]
    ];

    if (!isset($profiles[$profile])) {
        throw new InvalidArgumentException('Unknown database access profile: ' . $profile);
    }
    if (isset($connections[$profile])) {
        return $connections[$profile];
    }

    $host = getenv('LAB_DB_HOST') ?: '127.0.0.1';
    $port = (int) (getenv('LAB_DB_PORT') ?: 3306);
    $database = getenv('LAB_DB_NAME') ?: 'northstar';
    [$userEnv, $passwordEnv, $defaultUser, $defaultPassword] = $profiles[$profile];

    $username = getenv($userEnv);
    $password = getenv($passwordEnv);
    if ($username === false || $username === '') {
        $username = $defaultUser;
    }
    if ($password === false || $password === '') {
        $password = $defaultPassword;
    }

    $dsn = sprintf('mysql:host=%s;port=%d;dbname=%s;charset=utf8mb4', $host, $port, $database);
    $connections[$profile] = new PDO($dsn, $username, $password, [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
        PDO::ATTR_EMULATE_PREPARES => false,
        PDO::MYSQL_ATTR_MULTI_STATEMENTS => false,
    ]);

    return $connections[$profile];
}
