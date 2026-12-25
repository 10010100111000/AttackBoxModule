<?php
require_once __DIR__ . '/BaseController.php';

class APIController extends BaseController
{
    private function require_api_login(): bool
    {
        if (!isset($_SESSION['loggedin']) || $_SESSION['loggedin'] !== true) {
            http_response_code(401);
            return false;
        }
        return true;
    }

    public function get_version($router): string
    {
        if (!$this->require_api_login()) {
            return '';
        }
        return $this->json(['msg' => 'UHC API Version 1.0']);
    }

    public function get_routes($router): string
    {
        if (!$this->require_api_login()) {
            return '';
        }
        return $this->json([
            'v1' => [
                'user' => [
                    'GET' => [
                        '/api/v1' => 'Route List',
                        '/api/v1/invite/how/to/generate' => 'Instructions on invite code generation',
                        '/api/v1/invite/generate' => 'Generate invite code',
                        '/api/v1/invite/verify' => 'Verify invite code',
                        '/api/v1/user/auth' => 'Check if user is authenticated',
                        '/api/v1/user/vpn/generate' => 'Generate a new VPN configuration',
                        '/api/v1/user/vpn/regenerate' => 'Regenerate VPN configuration',
                        '/api/v1/user/vpn/download' => 'Download OVPN file'
                    ],
                    'POST' => [
                        '/api/v1/user/register' => 'Register a new user',
                        '/api/v1/user/login' => 'Login with existing user'
                    ]
                ],
                'admin' => [
                    'GET' => [
                        '/api/v1/admin/auth' => 'Check if user is admin'
                    ],
                    'POST' => [
                        '/api/v1/admin/vpn/generate' => 'Generate VPN for specific user'
                    ],
                    'PUT' => [
                        '/api/v1/admin/settings/update' => 'Update user settings'
                    ]
                ]
            ]
        ]);
    }
}
