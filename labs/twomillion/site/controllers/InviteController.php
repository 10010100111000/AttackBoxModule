<?php
require_once __DIR__ . '/BaseController.php';

class InviteController extends BaseController
{
    private function create_code(): string
    {
        $alphabet = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
        $raw = '';
        for ($index = 0; $index < 20; $index++) {
            $raw .= $alphabet[random_int(0, strlen($alphabet) - 1)];
        }
        return implode('-', str_split($raw, 5));
    }

    public function how_to_generate($router): string
    {
        return $this->json([
            '0' => 200,
            'success' => 1,
            'data' => [
                'data' => str_rot13('In order to generate the invite code, make a POST request to /api/v1/invite/generate'),
                'enctype' => 'ROT13'
            ],
            'hint' => 'Data is encrypted ...'
        ]);
    }

    public function generate($router): string
    {
        $code = $this->create_code();
        Database::getDatabase()->query(
            'INSERT INTO invite_codes (code, used) VALUES (?, 0)',
            ['s' => [$code]],
            false
        );
        return $this->json([
            '0' => 200,
            'success' => 1,
            'data' => [
                'code' => base64_encode($code),
                'format' => 'encoded'
            ]
        ]);
    }

    public function verify($router): string
    {
        $code = trim((string)($_POST['code'] ?? ''));
        if ($code === '') {
            return $this->json([
                '0' => 400,
                'success' => 0,
                'error' => ['message' => 'Missing parameter: code']
            ]);
        }

        $result = Database::getDatabase()->query(
            'SELECT id FROM invite_codes WHERE code = ? AND used = 0 LIMIT 1',
            ['s' => [$code]]
        );
        $valid = $result && $result->num_rows === 1;

        return $this->json([
            '0' => $valid ? 200 : 400,
            'success' => $valid ? 1 : 0,
            'data' => [
                'message' => $valid ? 'Invite code is valid!' : 'Invite code is invalid!'
            ]
        ]);
    }
}
