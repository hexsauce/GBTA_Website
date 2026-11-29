/* Gloria Beauty Training Academy: small, dependency-free site script */
(function () {
  'use strict';

  // The academy's WhatsApp number (016-832 1382), in international format without "+".
  var WA_NUMBER = '60168321382';
  var DEFAULT_MSG = "Hi GBTA! I'd like to know more about your courses.";

  function waLink(message) {
    return 'https://wa.me/' + WA_NUMBER + '?text=' + encodeURIComponent(message || DEFAULT_MSG);
  }

  // 1. WhatsApp links: <a data-wa="Your pre-filled message">. The plain wa.me href in the HTML still works without JS.
  document.querySelectorAll('[data-wa]').forEach(function (a) {
    a.href = waLink(a.getAttribute('data-wa'));
    a.target = '_blank';
    a.rel = 'noopener';
  });

  // 2. Mobile menu
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('site-nav');
  if (toggle && nav) {
    var setOpen = function (open) {
      toggle.setAttribute('aria-expanded', String(open));
      nav.classList.toggle('is-open', open);
    };
    toggle.addEventListener('click', function () {
      setOpen(toggle.getAttribute('aria-expanded') !== 'true');
    });
    nav.addEventListener('click', function (e) {
      if (e.target.closest('a')) setOpen(false);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
        setOpen(false);
        toggle.focus();
      }
    });
  }

  // 3. Current year in the footer
  document.querySelectorAll('[data-year]').forEach(function (el) {
    el.textContent = new Date().getFullYear();
  });

  // 4. YouTube: show a thumbnail, load the player only when clicked (faster pages, no tracking until play)
  document.querySelectorAll('[data-yt]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var iframe = document.createElement('iframe');
      iframe.src = 'https://www.youtube-nocookie.com/embed/' + btn.getAttribute('data-yt') + '?autoplay=1&rel=0';
      iframe.title = btn.getAttribute('aria-label') || 'Video';
      iframe.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture';
      iframe.allowFullscreen = true;
      btn.replaceWith(iframe);
    });
  });

  // 5. Gallery filter tabs: <button data-filter="graduation"> + items with data-cat="graduation"
  var tabs = document.querySelectorAll('[data-filter]');
  if (tabs.length) {
    var items = document.querySelectorAll('[data-cat]');
    tabs.forEach(function (tab) {
      tab.addEventListener('click', function () {
        var f = tab.getAttribute('data-filter');
        tabs.forEach(function (t) { t.setAttribute('aria-pressed', String(t === tab)); });
        items.forEach(function (item) {
          item.hidden = !(f === 'all' || item.getAttribute('data-cat') === f);
        });
      });
    });
  }

  // 6. Enquiry form: builds a WhatsApp (or email) message, so no server is needed
  var form = document.getElementById('enquiry-form');
  if (form) {
    var courseSelect = form.querySelector('[name="course"]');
    var wanted = new URLSearchParams(window.location.search).get('course');
    if (wanted && courseSelect) {
      Array.prototype.forEach.call(courseSelect.options, function (opt) {
        if (opt.getAttribute('data-key') === wanted) courseSelect.value = opt.value;
      });
    }

    var buildMessage = function () {
      var d = new FormData(form);
      var lines = ["Hi GBTA! I'd like to enquire about a course.", ''];
      var add = function (label, key) {
        var v = (d.get(key) || '').toString().trim();
        if (v) lines.push(label + ': ' + v);
      };
      add('Name', 'name');
      add('Phone', 'phone');
      add('Course', 'course');
      add('About me', 'background');
      add('Preferred start', 'start');
      var msg = (d.get('message') || '').toString().trim();
      if (msg) lines.push('', msg);
      return lines.join('\n');
    };

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!form.reportValidity()) return;
      window.open(waLink(buildMessage()), '_blank', 'noopener');
    });

    var emailBtn = document.getElementById('enquiry-email');
    if (emailBtn) {
      emailBtn.addEventListener('click', function () {
        if (!form.reportValidity()) return;
        var subject = 'Course enquiry' + (courseSelect && courseSelect.value ? ': ' + courseSelect.value : '');
        window.location.href = 'mailto:gloriabeautyacademy@gmail.com?subject=' +
          encodeURIComponent(subject) + '&body=' + encodeURIComponent(buildMessage());
      });
    }
  }
})();
