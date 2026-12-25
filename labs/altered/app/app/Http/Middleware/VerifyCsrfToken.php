<?php

namespace App\Http\Middleware;

use Illuminate\Foundation\Http\Middleware\VerifyCsrfToken as Middleware;

class VerifyCsrfToken extends Middleware
{
    /**
     * The PIN endpoint is session-bound but intentionally excluded from
     * CSRF verification, matching the public Altered request flow.
     *
     * @var array<int, string>
     */
    protected $except = [
        'api/resettoken',
    ];
}
