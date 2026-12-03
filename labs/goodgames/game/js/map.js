function initialize() {
  var container = document.getElementById("map-canvas");
  if (!container) return;

  // The third-party map API can be unavailable (for example, a blocked or
  // restricted demo key). Keep the Contact page usable with a clear fallback.
  if (typeof google === "undefined" || !google.maps) {
    container.classList.add("map-unavailable");
    container.textContent = "Map preview is unavailable. Please use the contact form to reach the GoodGames team.";
    return;
  }

  var position = new google.maps.LatLng(35.1795, -120.7315);
  var map = new google.maps.Map(container, {
    zoom: 14,
    center: position,
    mapTypeId: google.maps.MapTypeId.ROADMAP,
    scrollwheel: false,
    mapTypeControl: false,
    zoomControl: false,
    streetViewControl: false
  });
  var marker = new google.maps.Marker({
    map: map,
    position: position,
    title: "GoodGames community"
  });
  var infoWindow = new google.maps.InfoWindow({
    content: "<strong>GoodGames community</strong>"
  });
  google.maps.event.addListener(marker, "click", function () {
    infoWindow.open(map, marker);
  });
}

window.addEventListener("load", initialize);
