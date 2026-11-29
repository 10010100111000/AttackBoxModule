# Inject independent acceptance

The attacker is a temporary Python container on the same isolated Docker bridge. It does not mount the target filesystem and is never published.

The acceptance sequence uses only player-visible HTTP requests:

1. Upload a real PNG through the Zodd Cloud form.
2. Retrieve the image through /show_image.
3. Enumerate the upload directory using Java UrlResource.
4. Read /etc/passwd and the actual pom.xml through traversal.
5. Confirm Spring Boot 2.6.5, Java 11 and Spring Cloud Function Web 3.2.2.
6. Trigger a harmless OS command through the actual /functionRouter routing-expression header.
7. Invoke the loaded in-memory goal through the same SpEL evaluation and receive the exact Flag over a normal callback request.

The E2E does not use a mock /rce, debug endpoint, target filesystem mount, Worker or Docker socket.
