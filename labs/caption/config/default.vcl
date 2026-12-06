vcl 4.1;

backend default {
    .host = "127.0.0.1";
    .port = "8000";
}

sub vcl_recv {
    # Keep the authenticated Cookie for the backend, but deliberately use the
    # normal URL+Host cache key. X-Forwarded-Host is not part of that key.
    if (req.method == "GET" && req.url == "/firewalls") {
        return (hash);
    }

    return (pass);
}

sub vcl_backend_response {
    if (bereq.url == "/firewalls" && beresp.status == 200) {
        set beresp.ttl = 120s;
        set beresp.grace = 0s;
        unset beresp.http.Set-Cookie;
        unset beresp.http.Vary;
        set beresp.http.Cache-Control = "public, max-age=120";
        return (deliver);
    }

    set beresp.uncacheable = true;
    set beresp.ttl = 0s;
    return (deliver);
}

sub vcl_deliver {
    if (obj.hits > 0) {
        set resp.http.X-Cache = "HIT";
    } else {
        set resp.http.X-Cache = "MISS";
    }
}
