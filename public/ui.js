document.addEventListener("htmx:responseError", () => {
  document.querySelector("#connection-error").hidden = false;
});
document.addEventListener("htmx:sendError", () => {
  document.querySelector("#connection-error").hidden = false;
});
document.addEventListener("htmx:afterRequest", event => {
  if (event.detail.successful) {
    document.querySelector("#connection-error").hidden = true;
  }
});
