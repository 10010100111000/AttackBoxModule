document.addEventListener("DOMContentLoaded", function () {
    function setBackground() {
        var main = document.getElementById("main");
        if (main) {
            main.style.backgroundImage = "linear-gradient(135deg, #f5f7fa 0%, #e8edf3 100%)";
        }
    }

    setBackground();
});

function doUpload() {
    var fileInput = document.getElementById("fileToUpload");
    var errorAlert = document.getElementById("alert-uploaded-error");
    var successAlert = document.getElementById("alert-uploaded-success");

    if (!fileInput || fileInput.files.length === 0) {
        errorAlert.style.display = "block";
        successAlert.style.display = "none";
        errorAlert.textContent = "No file selected!";
        return;
    }

    var file = fileInput.files[0];
    var request = new XMLHttpRequest();

    request.onreadystatechange = function () {
        if (request.readyState === 4 && request.status === 200) {
            if (request.responseText.includes("Error:")) {
                errorAlert.style.display = "block";
                successAlert.style.display = "none";
                errorAlert.textContent = request.responseText;
            } else {
                errorAlert.style.display = "none";
                successAlert.textContent = request.responseText;
                successAlert.style.display = "block";
            }
        }
    };

    var formData = new FormData();
    formData.append("fileToUpload", file);
    request.open("POST", "upload.php", true);
    request.send(formData);
}
