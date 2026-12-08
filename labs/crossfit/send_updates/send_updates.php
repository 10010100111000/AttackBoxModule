<?php
require __DIR__ . '/vendor/autoload.php';
require __DIR__ . '/includes/config.php';
require __DIR__ . '/includes/db.php';
require __DIR__ . '/includes/functions.php';

use mikehaertl\shellcommand\Command;

$iterator = new FilesystemIterator($msg_dir, FilesystemIterator::SKIP_DOTS);
foreach ($iterator as $file) {
    if (!$file->isFile()) {
        continue;
    }

    $full_path = $file->getPathname();
    $message = file_get_contents($full_path);
    $result = $db->query('SELECT email FROM users');
    while ($row = $result->fetch_assoc()) {
        $command = new Command('/usr/bin/mail');
        $command->addArg('-s', 'IronPulse Club Newsletter', true);
        // The assignment remains argument two, preserving the upstream 1.6.0 behavior.
        $command->addArg($row['email'], $escape = true);
        $command->setStdIn($message);
        $command->execute();
    }
    unlink($full_path);
}

cleanup_invalid_subscribers($db);
