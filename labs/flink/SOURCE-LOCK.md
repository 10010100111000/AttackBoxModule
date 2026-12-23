# Flink source lock

## Reference identity and sources
- Platform: OffSec Proving Grounds Practice.
- Upstream: Apache Flink 2.0.0; the public Dashboard identifies 2.0.0.
- Public Docker base: `flink:2.0.0-scala_2.12-java21`, linux/amd64 manifest `sha256:3ad4cbfd2a5cc4c2e22aa760b54b90955e43d2bfe09616888955fa13bb399c1c`.
- Runtime base: `eclipse-temurin:21-jre-jammy`, linux/amd64 manifest `sha256:48841ca9a17ccf207f8dcdb68fb35032e1994620c3a2458868ffbcd5afe9c3ba`.
- No downloadable original OffSec VM disk image was found in the public references consulted; the original machine is reconstructed from public walkthrough evidence and the upstream Flink distribution.
- Runtime compatibility: Java 21 / class-file major version 65. The walkthrough records that a Java 25 class (major 69) fails with UnsupportedClassVersionError. The original reverse-shell JARs are plain Java main classes compiled with javac and packaged with jar; they do not need Flink API dependencies.
- Official source: https://github.com/apache/flink/tree/release-2.0
- Official Docker deployment: https://nightlies.apache.org/flink/flink-docs-release-2.0/docs/deployment/resource-providers/standalone/docker/
- Official CLI: https://nightlies.apache.org/flink/flink-docs-release-2.0/docs/deployment/cli/
- Official configuration: https://nightlies.apache.org/flink/flink-docs-release-2.0/docs/deployment/config/
- Independent walkthroughs:
  - https://medium.com/@ece.nicko23/proving-grounds-practice-flink-101dd04b46a4
  - https://rmfsales.com/?p=452
  - https://www.youtube.com/watch?v=j559EtJdBDY

## Confirmed machine behavior
| Area | Evidence | Reconstruction |
|---|---|---|
| Services | Public walkthrough finds SSH and HTTP; HTTP is the Flink Dashboard | Keep SSH/22 and native Dashboard/REST on 8081 |
| Dashboard | Apache Flink 2.0.0 | Use the upstream Dashboard and REST implementation |
| Initial access | Unauthenticated Submit New Job accepts a JAR and runs its main class | Keep native JAR upload and run available without authentication |
| Java compatibility | Runtime rejects class-file major 69 and accepts up to 65 | Java 21 runtime; payloads compiled with --release 21 |
| User identity | Uploaded JAR opens a shell as the Flink service user; local.txt is readable | Run JobManager/TaskManager as david; User Flag at /home/david/local.txt |
| Sudo | (root) NOPASSWD: /home/david/flink/bin/flink | Preserve the exact executable and narrow sudoers rule |
| Root access | A second JAR executed through sudo Flink CLI returns a root shell; proof.txt is readable | Verify a separate root callback and Root Flag at /root/proof.txt |

No Flink 2.0.0 CVE is used. The foothold is the deliberately exposed job-submission feature; the local privilege boundary is the sudo rule.

## Evidence conflict and scope
The December 2025 video summary says its second JAR sets SUID on /bin/bash. The November 2026 written walkthrough instead describes a second reverse-shell JAR and verifies root before reading proof.txt. These accounts agree on the essential boundary: a second user-controlled JAR is executed through the sudo-authorized Flink CLI as root. The reconstruction uses an external root-shell callback and does not add a SUID side effect, because that extra side effect is not consistently documented across the independent sources.

## Flink 2.0 execution-context verification

The upstream source confirms the two different execution identities used by the original chain:

- Dashboard submission: `JarRunHandler` creates a `PackagedProgram` and delegates to `DetachedApplicationRunner`. The runner calls `ClientUtils.executeProgram` with `WebSubmissionExecutorServiceLoader` and `EmbeddedExecutor`. The uploaded JAR main method is therefore invoked by the running JobManager process, which this Lab runs as `david`.
- Sudo CLI: `DefaultCLI.toConfiguration` selects `RemoteExecutor` for the ordinary `flink run` command. `CliFrontend.executeProgram` calls `ClientUtils.executeProgram` in the CLI process. The second JAR main method is invoked by the CLI client process before its Flink pipeline is submitted to the already-running cluster. This is client-side program invocation, not Flink's local MiniCluster executor. When the CLI is invoked through sudo, that main method runs as root; the submitted pipeline still executes on the david-owned cluster.

Relevant upstream Flink 2.0 source:
- https://github.com/apache/flink/blob/release-2.0/flink-runtime-web/src/main/java/org/apache/flink/runtime/webmonitor/handlers/JarRunHandler.java
- https://github.com/apache/flink/blob/release-2.0/flink-clients/src/main/java/org/apache/flink/client/deployment/application/DetachedApplicationRunner.java
- https://github.com/apache/flink/blob/release-2.0/flink-clients/src/main/java/org/apache/flink/client/deployment/application/executors/EmbeddedExecutor.java
- https://github.com/apache/flink/blob/release-2.0/flink-clients/src/main/java/org/apache/flink/client/cli/DefaultCLI.java
- https://github.com/apache/flink/blob/release-2.0/flink-clients/src/main/java/org/apache/flink/client/cli/CliFrontend.java

## Explicitly unconfirmed facts
The public sources do not expose the original VM disk, exact Linux distribution, complete Flink config.yaml, or original service startup scripts. The username david is evidenced by the sudo path and walkthrough. The E2E callback must prove that the second JAR main method runs in the sudo-invoked CLI process as UID 0. The submitted Flink pipeline may still run on the existing david-owned cluster; this distinction is part of the original execution model.

## Shell-only JAR response behavior

The original payloads are plain Java main classes that start a shell and do not submit a Flink dataflow. Flink 2.0 therefore returns HTTP 400 with `No jobs included in application.` after invoking the main class. This response does not undo the already-started child shell. The E2E explicitly verifies this expected response and separately proves the external `david` callback and Flag. The same client-side main invocation model explains why the sudo Flink CLI can start the root shell before reporting that no Flink job was submitted.

## Permission reconstruction caveat

The public references show the sudoers rule but do not show the owner/mode of the original `/home/david/flink/bin/flink` file or its parent directories. This reconstruction makes the Flink installation root-owned and read-only, so the documented NOPASSWD JAR-execution path remains the modeled privilege boundary rather than silently introducing an unverified writable-sudo-binary shortcut. Treat this owner/mode as a reconstruction choice, not a recovered original fact.

## Normal application scope
Retain the upstream Flink Dashboard and REST endpoints: overview, jobs, TaskManagers, configuration, uploaded JARs, job details and Submit New Job. Start one JobManager and one TaskManager in a single-node standalone session cluster. Do not replace the UI with a custom upload form, create fake REST endpoints, or add a test-only Flag route.
