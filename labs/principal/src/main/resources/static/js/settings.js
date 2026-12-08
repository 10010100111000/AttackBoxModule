(async function () {
  const target = document.querySelector("#settings-content");
  if (!target) return;
  try {
    await Principal.requireSession();
    const data = await Principal.api("/api/settings");
    target.replaceChildren();

    const framework = document.createElement("p");
    framework.textContent = data.security.authFramework + " " + data.security.authFrameworkVersion;
    const encryption = document.createElement("p");
    encryption.textContent = "Token encryption: " + data.security.tokenEncryption;
    const signing = document.createElement("p");
    signing.textContent = "Inner signature: " + data.security.innerSignature;
    const endpoint = document.createElement("p");
    endpoint.textContent = "Public key endpoint: " + data.security.jwksEndpoint;
    const deploymentCredential = document.createElement("p");
    deploymentCredential.textContent = "Deployment encryption key: " + data.security.encryptionKey;

    const infrastructureTitle = document.createElement("h3");
    infrastructureTitle.textContent = "Infrastructure";
    const ssh = document.createElement("p");
    ssh.textContent = "SSH certificate authentication: " + data.infrastructure.sshCertAuth;
    const caPath = document.createElement("p");
    caPath.textContent = "SSH CA path: " + data.infrastructure.sshCaPath;
    const database = document.createElement("p");
    database.textContent = "Database: " + data.infrastructure.database;

    const auditTitle = document.createElement("h3");
    auditTitle.textContent = data.auditRecord.title;
    const auditDetails = document.createElement("p");
    auditDetails.textContent = data.auditRecord.details;
    const flagLabel = document.createElement("label");
    flagLabel.textContent = "Audit evidence";
    const flag = document.createElement("code");
    flag.className = "code-value";
    flag.textContent = data.auditRecord.flag;

    target.append(
      framework, encryption, signing, endpoint, deploymentCredential,
      infrastructureTitle, ssh, caPath, database,
      auditTitle, auditDetails, flagLabel, flag
    );
  } catch (error) {
    if (error.status === 401) return;
    Principal.notice("#settings-notice", error.status === 403
      ? "Administrator access is required to view security settings."
      : error.message, "error");
  }
})();
