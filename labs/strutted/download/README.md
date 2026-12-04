# Strutted deployment bundle

This archive contains the independently implemented image-hosting application's Maven project and a small example deployment context. The service is built with Java 17 and Apache Struts 6.3.0.1.

The archive is provided for application integration and deployment review. It does not include runtime Flag files or the live container account database.

Build with Maven using the standard clean package lifecycle. The resulting WAR can be deployed to Apache Tomcat 9. The application uses a local SQLite database for share-link metadata and stores uploaded images below the Tomcat web application directory.
