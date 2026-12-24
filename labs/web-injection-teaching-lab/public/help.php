<?php
require __DIR__ . '/../app/bootstrap.php';

$view = isset($_GET['view']) && is_string($_GET['view']) ? $_GET['view'] : 'shipping.php';
lab_render_header('Help Center');
?>
<div class="row">
    <div class="col-md-3">
        <div class="list-group">
            <a class="list-group-item list-group-item-action" href="/help.php?view=shipping.php">Shipping</a>
            <a class="list-group-item list-group-item-action" href="/help.php?view=returns.php">Returns</a>
        </div>
    </div>
    <div class="col-md-9">
        <?php
        include APP_ROOT . '/views/help/' . $view;
        ?>
    </div>
</div>
<?php lab_render_footer(); ?>
