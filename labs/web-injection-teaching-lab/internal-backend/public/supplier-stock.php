<?php
$sku = isset($_GET['sku']) && is_string($_GET['sku']) ? $_GET['sku'] : '';
$known = [
    'NS-DOCK-08' => ['available' => 17, 'warehouse' => 'East distribution'],
    'NS-SSD-14' => ['available' => 8, 'warehouse' => 'Central distribution'],
    'NS-NET-08' => ['available' => 4, 'warehouse' => 'North distribution'],
];
$stock = $known[$sku] ?? ['available' => 0, 'warehouse' => 'Unknown'];
header('Content-Type: application/json; charset=utf-8');
echo json_encode([
    'service' => 'Northstar supplier stock',
    'sku' => $sku,
    'available' => $stock['available'],
    'warehouse' => $stock['warehouse'],
]);
