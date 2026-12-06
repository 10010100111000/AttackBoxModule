vcl 4.0;

import std;

backend default {
    .host = "127.0.0.1";
    .port = "8000";
}

sub vcl_recv {
    unset req.http.proxy;

    if (req.method == "XCGFULLBAN") {
        ban("req.http.host ~ .*");
        return (synth(200, "Full cache cleared"));
    }

    # The original portal's /firewalls response is shared for 120 seconds.
    # X-Forwarded-Host is deliberately not part of the default cache key.
    if (req.method == "GET" && req.url == "/firewalls") {
        return (hash);
    }

    return (pass);
}

sub vcl_backend_response {
    if (bereq.url == "/firewalls" && beresp.status == 200) {
        set beresp.ttl = 120s;
        set beresp.http.Cache-Control = "public, max-age=120";
        unset beresp.http.Set-Cookie;
        unset beresp.http.Vary;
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
