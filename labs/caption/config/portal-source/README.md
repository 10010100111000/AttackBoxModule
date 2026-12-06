# Caption Portal configuration repository

This public repository contains the reverse-proxy and cache configuration used by Caption Networks. The original application source is not part of this repository.

The first commit contains the former global HTTP authentication configuration. A later commit removes the user list and replaces the global challenge with explicit path ACLs for the protected operations routes. Git history is intentionally retained.
