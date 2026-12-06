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

    if (req.url ~ "^/firewalls" && req.url ~ "(\\?|\\&)ip=10\\.10\\..*") {
        return (hash);
    }

    return (pass);
}

sub vcl_backend_response {
    if (bereq.url ~ "^/firewalls" &&
        bereq.url ~ "(\\?|\\&)ip=10\\.10\\..*" &&
        beresp.status == 200) {
        set beresp.ttl = 120s;
        set beresp.http.Cache-Control = "public, max-age=120";
        return (deliver);
    }

    set beresp.uncacheable = true;
    set beresp.ttl = 0s;
    return (deliver);
}

sub vcl_deliver {
    if (obj.hits == 1) {
        set resp.http.X-Cache = "HIT";
        std.log("client_ip: " + regsub(req.url, ".*ip=([^&]+)&?.*", "\\1"));
    }

    if (obj.hits == 0) {
        set resp.http.X-Cache = "MISS";
    } else {
        unset resp.http.X-Cache;
    }
}
