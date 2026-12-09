vcl 4.0;
backend default { .host = "127.0.0.1"; .port = "8080"; }
sub vcl_recv { if (req.url ~ "/static") { return (hash); } }
sub vcl_backend_response {
  if (bereq.url ~ "/static") {
    set beresp.http.cache-control = "public, max-age=240";
    set beresp.ttl = 1d;
    return (deliver);
  }
}
sub vcl_deliver { }
