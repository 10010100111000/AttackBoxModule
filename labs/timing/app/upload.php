<?php
declare(strict_types=1);
// Placeholder for authenticated image upload handler.
// Validate MIME type, extension allowlist, size limit, and target storage path here.
header('Content-Type: application/json; charset=utf-8');
http_response_code(501);
echo json_encode(['error' => 'Not implemented']);
