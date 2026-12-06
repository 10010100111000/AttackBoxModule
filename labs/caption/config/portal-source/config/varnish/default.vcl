vcl 4.0;

backend default {
    .host = "127.0.0.1";
    .port = "8000";
}

sub vcl_recv {
    // update for prod - CR-3045
}

sub vcl_backend_response {
    // update for prod - CR-3045
}

sub vcl_deliver {
    // update for prod - CR-3045
}
