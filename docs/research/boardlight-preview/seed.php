<?php
// CLI-only fixture loader; not served by Apache.
if (PHP_SAPI !== 'cli') { exit(1); }
require_once '/var/www/html/master.inc.php';
require_once DOL_DOCUMENT_ROOT.'/societe/class/societe.class.php';
require_once DOL_DOCUMENT_ROOT.'/product/class/product.class.php';
require_once DOL_DOCUMENT_ROOT.'/commande/class/commande.class.php';
require_once DOL_DOCUMENT_ROOT.'/compta/facture/class/facture.class.php';

$marker = '/var/www/documents/.boardlight-fixtures-v1';
if (is_file($marker)) { exit(0); }
function must($result, $object, $operation) {
    if ($result <= 0) {
        throw new RuntimeException($operation.': '.$object->error.' '.implode('; ', $object->errors ?? []));
    }
    return $result;
}
$user = new User($db);
must($user->fetch(0, getenv('DOLI_ADMIN_LOGIN') ?: 'admin'), $user, 'load fixture administrator');
$user->getrights();
try {
    $customers = [];
    foreach (['Northwind Fabrication', 'Cedar Office Supply', 'Harbor Logistics'] as $name) {
        $customer = new Societe($db);
        $customer->name = $name;
        $customer->client = 1;
        $customer->status = 1;
        $customers[] = must($customer->create($user), $customer, 'create customer');
    }
    $products = [];
    foreach ([['BL-100', 'Desk Lamp', 45], ['BL-200', 'Task Chair', 180], ['BL-300', 'Storage Cabinet', 240]] as [$ref, $label, $price]) {
        $product = new Product($db);
        $product->ref = $ref;
        $product->label = $label;
        $product->type = 0;
        $product->status = 1;
        $product->status_buy = 1;
        $product->price = $price;
        $product->price_base_type = 'HT';
        $product->tva_tx = 0;
        $products[] = [must($product->create($user), $product, 'create product'), $label, $price];
    }
    foreach ($customers as $i => $customerId) {
        [$productId, $label, $price] = $products[$i];
        $order = new Commande($db);
        $order->socid = $customerId;
        $order->date = dol_now();
        must($order->create($user), $order, 'create order');
        must($order->addline($label, $price, 2, 0, 0, 0, $productId), $order, 'create order line');
        $invoice = new Facture($db);
        $invoice->socid = $customerId;
        $invoice->date = dol_now();
        $invoice->type = 0;
        must($invoice->create($user), $invoice, 'create draft invoice');
        must($invoice->addline($label, $price, 2, 0, 0, 0, $productId), $invoice, 'create invoice line');
    }
    if (file_put_contents($marker, "fixtures-v1\n") === false) { throw new RuntimeException('Cannot write fixture marker'); }
    echo "BoardLight synthetic business fixtures created.\n";
} catch (Throwable $e) {
    fwrite(STDERR, $e->getMessage()."\n");
    exit(1);
}
