<?php

namespace App\Rules;

use Illuminate\Contracts\Validation\Rule;

class SafeUrlRule implements Rule
{
    private string $msg = '';

    public function passes($attribute, $value): bool
    {
        $host = parse_url($value, PHP_URL_HOST);
        $ip = ip2long(gethostbyname((string) $host));

        if (
            (ip2long('127.0.0.0') >> 24) === ($ip >> 24) ||
            (ip2long('192.168.0.0') >> 16) === ($ip >> 16) ||
            (ip2long('10.10.11.0') >> 8) === ($ip >> 8) ||
            (ip2long('10.129.0.0') >> 16) === ($ip >> 16) ||
            0 === ($ip >> 24)
        ) {
            $this->msg = "The host given in the {$attribute} field is not allowed";
            return false;
        }

        return true;
    }

    public function message(): string
    {
        return $this->msg;
    }
}
