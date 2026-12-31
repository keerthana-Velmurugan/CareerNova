const fileInput = document.getElementById("resume");
const fileLabel = document.getElementById("fileName");
const form = document.getElementById("analyzeForm");
const submitButton = document.getElementById("submitBtn");

if (fileInput && fileLabel) {
  fileInput.addEventListener("change", function () {
    fileLabel.textContent = this.files && this.files.length
      ? this.files[0].name
      : "Choose your resume";
  });
}
if (form && submitButton) {
  form.addEventListener("submit", function () {
    submitButton.disabled = true;
    submitButton.textContent = "Analyzing...";
  });
}
