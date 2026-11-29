# Inject — Writeup

## 1. Reconnaissance

Start with the normal Zodd Cloud website. Explore the Home, Blogs, Register and Upload pages before testing parameters. The Register page is unfinished; the Upload page is the meaningful attack surface.

Upload a legitimate image first. Observe the returned /show_image?img=<filename> URL and fetch the image normally.

## 2. Directory listing and path traversal

The image viewer constructs a Java file URL from a fixed uploads directory and the supplied img value. It does not canonicalize the resolved path or verify that it remains below the upload directory.

Try a directory path first:

    /show_image?img=.

Then move upward from /var/www/WebApp/src/main/uploads/:

    /show_image?img=../../../pom.xml
    /show_image?img=../../../../../../etc/passwd

The directory listing reveals the Java project layout. The file disclosure confirms the Linux users and gives you the application build metadata.

## 3. Fingerprint the real dependency

Read pom.xml. The important values are Spring Boot 2.6.5, Java 11 and spring-cloud-function-web 3.2.2.

Do not confuse this with Spring4Shell (CVE-2022-22965). The vulnerable component here is Spring Cloud Function Web, and the relevant issue is CVE-2022-22963.

Spring's advisory confirms that Spring Cloud Function 3.2.2 is affected and 3.2.3 is the fixed release.

## 4. Identify the vulnerable routing surface

Spring Cloud Function Web exposes /functionRouter. Its routing expression can be supplied in the spring.cloud.function.routing-expression request header. In the affected release, the expression is evaluated as SpEL without the required neutralization.

The application response may be HTTP 500 even when the expression side effect has executed. Treat the response as a blind execution signal, not proof that the payload failed.

A harmless command-execution proof is to create a marker in /tmp and then verify it through the file viewer. In a real player session, a callback or reverse shell gives a more useful command channel.

## 5. Retrieve the Web goal

The Flag is loaded into the application's in-memory FlagVault during startup and the baked seed file is removed. The vulnerable SpEL evaluation can invoke the loaded static method and send its value to an HTTP callback. The acceptance client uses this same real routing-expression evaluation to compare the exact value against the versioned Challenge answer.

This is a single Web objective. It does not require SSH access, switching to phil, or the original Ansible/root stage.

## 6. Key lessons

- Use upload behavior to discover the real file-serving endpoint.
- Test directory paths as well as individual files.
- Treat LFI as a reconnaissance primitive: build files and dependency metadata can reveal the actual attack surface.
- Distinguish Spring Cloud Function CVE-2022-22963 from Spring4Shell CVE-2022-22965.
- Verify the affected component version against the vendor advisory, not an arbitrary secondary writeup.
- A blind RCE response can be an error while the side effect still succeeds.
- Keep the achieved OS identity and the scope of the Challenge precise.
