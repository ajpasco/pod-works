// The only script of ours (rules/htmx.md). It builds no HTML and calls no server itself. Its jobs so
// far: show the two R-21 messages when htmx gets an error or no answer, focus the first field with
// an error, read the device's time zone, read the secret part of a reset or invite link after "#",
// open the device's own calendar beside a typed date (S-5), and copy the invite link (S-6).
// Every call to the server is an htmx attribute in a template.
(function () {
  "use strict";

  var SERVER_ERROR = "Something went wrong on our end, and nothing was saved. Please try again.";
  var NO_ANSWER = "Couldn't reach the server. Check your connection and try again.";

  function alertBox(message) {
    var box = document.createElement("div");
    box.className = "alert";
    box.setAttribute("role", "alert");
    box.setAttribute("data-r21", "");
    box.textContent = message;
    return box;
  }

  function clearMessages(elt) {
    var scope = elt.tagName === "FORM" ? elt : elt.parentNode;
    if (!scope) return;
    scope.querySelectorAll("[data-r21]").forEach(function (box) { box.remove(); });
  }

  // A screen whose content did not arrive: the message replaces the indicator, with Try again (R-23).
  function screenFailed(elt, message) {
    if (!elt.hasAttribute("data-loading-html")) {
      elt.setAttribute("data-loading-html", elt.innerHTML);
    }
    var retry = document.createElement("button");
    retry.type = "button";
    retry.className = "btn secondary";
    var icon = document.createElement("span");
    icon.className = "ic i-retry";
    icon.setAttribute("aria-hidden", "true");
    retry.append(icon, "Try again");
    retry.addEventListener("click", function () {
      elt.innerHTML = elt.getAttribute("data-loading-html");
      htmx.trigger(elt, "retry");
    });
    // The screen's heading stays above the message: a page head, an auth head such as the reset
    // page's, or a lone h1 such as the invite page's, which is read aloud only.
    var kept = Array.prototype.slice.call(
      elt.querySelectorAll(":scope > .page-head, :scope > .auth-head, :scope > h1")
    );
    elt.replaceChildren.apply(elt, kept.concat([alertBox(message), retry]));
  }

  // An action that failed: the message at the top of the form, or beside the button. What was
  // typed stays, because htmx swaps nothing on a failure (R-21). The form's earlier message, such as
  // "Email or password is incorrect.", gives way to this one. A form marked data-clear-passwords
  // (sign-in, S-2; sign-up, B-3; set password, S-3) also loses its passwords.
  function actionFailed(elt, message) {
    clearMessages(elt);
    if (elt.tagName === "FORM") {
      elt.querySelectorAll(".alert").forEach(function (box) { box.remove(); });
      if (elt.hasAttribute("data-clear-passwords")) {
        elt.querySelectorAll('input[type="password"]').forEach(function (field) { field.value = ""; });
      }
      elt.insertBefore(alertBox(message), elt.firstChild);
    } else {
      elt.insertAdjacentElement("afterend", alertBox(message));
    }
  }

  function failed(message) {
    return function (event) {
      var elt = event.detail.elt;
      // A request no one pressed for, such as "Ends the next day" (S-5), fails quietly: the
      // button that saves will say so.
      if (elt.hasAttribute("data-quiet")) return;
      if (elt.hasAttribute("data-screen")) {
        screenFailed(elt, message);
      } else {
        actionFailed(elt, message);
      }
    };
  }

  function focusFirstError() {
    var field = document.querySelector('[aria-invalid="true"]');
    if (field) field.focus();
  }

  // A time zone list with nothing chosen yet takes the device's zone, when the list has it (R-2).
  function chooseDeviceZone() {
    var zone;
    try {
      zone = Intl.DateTimeFormat().resolvedOptions().timeZone;
    } catch (error) {
      return;
    }
    document.querySelectorAll("select[data-device-zone]").forEach(function (select) {
      if (select.value || !zone) return;
      Array.prototype.forEach.call(select.options, function (option) {
        if (option.value === zone) select.value = zone;
      });
    });
  }

  // A typed date (MM/DD/YYYY) with a calendar button beside it (R-11). The button opens the device's
  // own date picker, starting on the typed date; the picked date is written into the typed field.
  function typedToPicked(text) {
    var parts = /^\s*(\d{1,2})\/(\d{1,2})\/(\d{4})\s*$/.exec(text);
    if (!parts) return "";
    return parts[3] + "-" + ("0" + parts[1]).slice(-2) + "-" + ("0" + parts[2]).slice(-2);
  }

  function openPicker(button) {
    var picker = document.getElementById(button.getAttribute("data-pick-date"));
    var typed = document.getElementById(picker.getAttribute("data-fills"));
    picker.value = typedToPicked(typed.value);
    try {
      picker.showPicker();
    } catch (error) {
      picker.focus();
    }
  }

  document.addEventListener("click", function (event) {
    var button = event.target.closest && event.target.closest("[data-pick-date]");
    if (button) openPicker(button);
  });
  document.addEventListener("keydown", function (event) {
    if (event.key !== "Enter" && event.key !== " ") return;
    if (!event.target.hasAttribute || !event.target.hasAttribute("data-pick-date")) return;
    event.preventDefault();
    openPicker(event.target);
  });
  document.addEventListener("change", function (event) {
    var picker = event.target;
    if (!picker.hasAttribute || !picker.hasAttribute("data-fills")) return;
    var parts = picker.value.split("-");
    if (parts.length !== 3) return;
    var typed = document.getElementById(picker.getAttribute("data-fills"));
    typed.value = parts[1] + "/" + parts[2] + "/" + parts[0];
  });

  // Copy link (R-19, R-23): copies the invite link on the device and shows "Link copied." at
  // once. It sends nothing to the server. The copy by selection works in every browser inside a
  // press; the clipboard API is the second way.
  function copyLink(button) {
    var source = document.getElementById(button.getAttribute("data-copy"));
    var note = document.getElementById(button.getAttribute("data-copied"));
    if (!source || !note) return;
    var shown = function () { note.hidden = false; };
    var selection = window.getSelection();
    var range = document.createRange();
    range.selectNodeContents(source);
    selection.removeAllRanges();
    selection.addRange(range);
    var copied = false;
    try {
      copied = document.execCommand("copy");
    } catch (error) {
      copied = false;
    }
    selection.removeAllRanges();
    if (copied) {
      shown();
    } else if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(source.textContent.trim()).then(shown, function () {});
    }
  }

  document.addEventListener("click", function (event) {
    var button = event.target.closest && event.target.closest("[data-copy]");
    if (button) copyLink(button);
  });

  // A reset or invite link's secret is after "#", which a browser never sends, so no request line
  // or log holds it. A request from an element marked data-hash-token carries it in its body (R-3,
  // R-7).
  document.addEventListener("htmx:configRequest", function (event) {
    if (event.detail.elt.hasAttribute("data-hash-token")) {
      event.detail.parameters.token = window.location.hash.slice(1);
    }
  });
  document.addEventListener("htmx:beforeRequest", function (event) {
    clearMessages(event.detail.elt);
  });
  document.addEventListener("htmx:responseError", failed(SERVER_ERROR));
  document.addEventListener("htmx:sendError", failed(NO_ANSWER));
  document.addEventListener("htmx:timeout", failed(NO_ANSWER));
  document.addEventListener("htmx:afterSettle", focusFirstError);
  document.addEventListener("DOMContentLoaded", focusFirstError);
  document.addEventListener("DOMContentLoaded", chooseDeviceZone);
})();
