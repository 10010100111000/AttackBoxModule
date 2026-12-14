<?php
declare(strict_types=1);

use Hvatum\OpenIDConnect\Client\Provider\OpenIDConnectProvider;

function campus_oidc_provider(): OpenIDConnectProvider
{
    static $provider = null;
    if ($provider instanceof OpenIDConnectProvider) {
        return $provider;
    }

    $issuer = env_value('OIDC_ISSUER');
    $clientId = env_value('OIDC_CLIENT_ID', 'campushub-php');
    $clientSecret = env_value('OIDC_CLIENT_SECRET');
    $redirectUri = env_value('OIDC_REDIRECT_URI');
    $cacheDir = env_value('OIDC_CACHE_DIR', '/var/lib/campus-hub-rp/cache');

    if (!$issuer || !$clientSecret || !$redirectUri) {
        throw new RuntimeException('OIDC_ISSUER, OIDC_CLIENT_SECRET and OIDC_REDIRECT_URI must be configured');
    }
    if (env_value('APP_ENV', 'development') === 'production'
        && (!str_starts_with($issuer, 'https://') || !str_starts_with($redirectUri, 'https://'))) {
        throw new RuntimeException('Production OIDC issuer and callback URI must use HTTPS');
    }

    if (!is_dir($cacheDir) && !mkdir($cacheDir, 0700, true) && !is_dir($cacheDir)) {
        throw new RuntimeException('Unable to create OIDC metadata cache directory');
    }

    $provider = new OpenIDConnectProvider([
        'clientId' => $clientId,
        'clientSecret' => $clientSecret,
        'redirectUri' => $redirectUri,
        'issuer' => $issuer,
    ], [
        'cache' => new \Symfony\Component\Cache\Simple\FilesystemCache(
            'campushub-oidc',
            3600,
            $cacheDir
        ),
    ]);

    return $provider;
}
