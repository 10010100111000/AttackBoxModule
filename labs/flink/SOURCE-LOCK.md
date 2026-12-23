# Flink source lock

- Reference: OffSec Proving Grounds Practice, Flink.
- Upstream runtime: Apache Flink 2.0.0, Scala 2.12, Java 21.
- Official project: https://github.com/apache/flink/tree/release-2.0
- Official documentation: https://nightlies.apache.org/flink/flink-docs-release-2.0/
- CLI: https://nightlies.apache.org/flink/flink-docs-release-2.0/docs/deployment/cli/
- REST API: https://nightlies.apache.org/flink/flink-docs-release-2.0/docs/ops/rest_api/
- Independent references:
  - https://medium.com/@ece.nicko23/proving-grounds-practice-flink-101dd04b46a4
  - https://medium.com/@nPmHacks/proving-grounds-flink-walkthrough-7f8b8b1a1e6d

## Reconstructed behavior
- Native Flink dashboard / REST API, including unauthenticated JAR upload and execution.
- JobManager and TaskManager run as unprivileged `david`.
- User Flag is `/home/david/local.txt`.
- Sudo permits only `/home/david/flink/bin/flink` as root.
- Root Flag is `/root/proof.txt`.

The initial foothold is the exposed job-submission feature, not a claimed CVE. The sudo CLI stage is a separate local privilege boundary.

## Explicit reconstruction assumption
The public walkthroughs do not expose the complete original Flink configuration. This reconstruction sets `execution.target: local` so a root-invoked CLI job runs in its in-process MiniCluster. The root callback must prove UID 0 before the Lab can pass E2E; if it does not, this design must be revised.

The original Linux distribution and exact full service configuration are not established by the available public sources. The Lab uses an upstream Flink 2.0.0 image with Java 21, a single-node standalone cluster, and the real upstream dashboard. No custom dashboard, fake REST endpoint, or test-only Flag API is intended.
