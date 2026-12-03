async function loadServices() {
  const output = document.getElementById("services");
  output.textContent = "Loading service state...";
  try {
    const response = await fetch("/list_services");
    if (!response.ok) throw new Error("Service list unavailable");
    const result = await response.json();
    output.textContent = (result.services || []).join("\n");
  } catch (error) {
    output.textContent = "Unable to retrieve service state.";
  }
}

function serviceAction() {
  window.alert("This feature is not available.");
}

function checkAttacks() {
  const output = document.getElementById("attack-status");
  output.hidden = false;
  output.textContent = "Attack monitoring is not available.";
}
