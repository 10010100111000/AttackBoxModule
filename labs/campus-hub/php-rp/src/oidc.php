<?php
declare(strict_types=1);

use Hvatum\OAuth2\Client\Provider\OpenIDConnectProvider;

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
    $postLogoutUri = env_value('OIDC_POST_LOGOUT_URI');

    if (!$issuer || !$clientSecret || !$redirectUri) {
        throw new RuntimeException('OIDC_ISSUER, OIDC_CLIENT_SECRET and OIDC_REDIRECT_URI must be configured');
    }
    if (env_value('APP_ENV', 'development') === 'production'
        && (!str_starts_with($issuer, 'https://') || !str_starts_with($redirectUri, 'https://'))) {
        throw new RuntimeException('Production OIDC issuer and callback URI must use HTTPS');
    }
    if (env_value('APP_ENV', 'development') === 'production'
        && $postLogoutUri !== null && !str_starts_with($postLogoutUri, 'https://')) {
        throw new RuntimeException('Production post-logout URI must use HTTPS');
    }

    $provider = new OpenIDConnectProvider([
        'clientId' => $clientId,
        'clientSecret' => $clientSecret,
        'redirectUri' => $redirectUri,
        'issuer' => $issuer,
    ]);

    return $provider;
}
