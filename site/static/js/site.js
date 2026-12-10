/* Cyber Journey — local progress, navigation, search and reading affordances */
(function () {
  'use strict';

  var root = document.documentElement;
  var body = document.body;
  var $ = function (selector, scope) {
    return (scope || document).querySelector(selector);
  };
  var $$ = function (selector, scope) {
    return Array.prototype.slice.call((scope || document).querySelectorAll(selector));
  };

  var progressData = window.CJ_PROGRESS || { days: [], capstone: [], modules: [] };
  var STORAGE_KEY = 'cj-progress-v1';
  var state = { days: new Set(), capstone: new Set() };

  var dayById = {};
  progressData.days.forEach(function (day) {
    dayById[day.id] = day;
  });
  var capstoneById = {};
  progressData.capstone.forEach(function (item) {
    capstoneById[item.id] = item;
  });
  var coreIdSet = new Set(
    progressData.days
      .filter(function (day) {
        return day.n <= 90;
      })
      .map(function (day) {
        return day.id;
      })
  );

  function loadState() {
    state.days = new Set();
    state.capstone = new Set();
    try {
      var raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return;
      var parsed = JSON.parse(raw);
      (parsed.days || []).forEach(function (id) {
        if (dayById[id]) state.days.add(id);
      });
      (parsed.capstone || []).forEach(function (id) {
        if (capstoneById[id]) state.capstone.add(id);
      });
    } catch (error) {
      /* Storage can be disabled or stale; start clean. */
    }
  }

  function saveState() {
    try {
      localStorage.setItem(
        STORAGE_KEY,
        JSON.stringify({
          version: 1,
          updatedAt: new Date().toISOString(),
          days: Array.from(state.days),
          capstone: Array.from(state.capstone)
        })
      );
    } catch (error) {
      /* A blocked storage write should never break the page. */
    }
  }

  function coreDone() {
    var count = 0;
    coreIdSet.forEach(function (id) {
      if (state.days.has(id)) count += 1;
    });
    return count;
  }

  function careerDays() {
    return progressData.days.filter(function (day) {
      return day.n > 90;
    });
  }

  function careerDone() {
    return careerDays().filter(function (day) {
      return state.days.has(day.id);
    }).length;
  }

  function capstoneDone() {
    return progressData.capstone.filter(function (item) {
      return state.capstone.has(item.id);
    }).length;
  }

  function setMeter(element, done, total) {
    if (!element) return;
    element.style.width = (total > 0 ? (done / total) * 100 : 0) + '%';
  }

  function statusFor(done, total) {
    if (done === 0) return 'Not started';
    if (done >= total) return 'Complete';
    return done + ' / ' + total + ' days';
  }

  function applyStatusClass(element, done, total) {
    if (!element) return;
    element.classList.toggle('is-progress', done > 0 && done < total);
    element.classList.toggle('is-complete', total > 0 && done >= total);
  }

  function updateModuleContainers() {
    $$('[data-module][data-start]').forEach(function (container) {
      var start = parseInt(container.getAttribute('data-start'), 10);
      var end = parseInt(container.getAttribute('data-end'), 10);
      if (isNaN(start) || isNaN(end)) return;
      var ids = progressData.days
        .filter(function (day) {
          return day.n >= start && day.n <= end;
        })
        .map(function (day) {
          return day.id;
        });
      var done = ids.filter(function (id) {
        return state.days.has(id);
      }).length;
      var status = container.querySelector('[data-module-status]');
      if (status) {
        status.textContent = statusFor(done, ids.length);
        applyStatusClass(status, done, ids.length);
      }
    });
  }

  function updateModuleScopes() {
    $$('[data-module-scope]').forEach(function (scope) {
      var start = parseInt(scope.getAttribute('data-start'), 10);
      var end = parseInt(scope.getAttribute('data-end'), 10);
      var ids = progressData.days
        .filter(function (day) {
          return day.n >= start && day.n <= end;
        })
        .map(function (day) {
          return day.id;
        });
      var done = ids.filter(function (id) {
        return state.days.has(id);
      }).length;
      var count = scope.querySelector('[data-module-count]');
      var bar = scope.querySelector('[data-module-bar]');
      var text = scope.querySelector('[data-module-status-text]');
      if (count) count.textContent = done + ' / ' + ids.length;
      setMeter(bar, done, ids.length);
      if (text) {
        text.textContent =
          done === 0
            ? 'Not started'
            : done >= ids.length
              ? 'Module complete'
              : done + ' of ' + ids.length + ' days logged';
      }
    });
  }

  function updateGroupSections() {
    $$('.check-phase[data-group]').forEach(function (section) {
      var inputs = $$('input[data-progress-id]', section);
      var total = inputs.length;
      var done = inputs.filter(function (input) {
        return state.days.has(input.getAttribute('data-progress-id'));
      }).length;
      var count = section.querySelector('[data-group-count]');
      var bar = section.querySelector('[data-group-bar]');
      if (count) count.textContent = done + ' / ' + total;
      setMeter(bar, done, total);
    });
  }

  function updateTrackerSummary() {
    var done = coreDone();
    var trackerCount = $('#tracker-count');
    if (trackerCount) trackerCount.textContent = String(done);
    setMeter($('#tracker-bar'), done, 90);

    var careerTotal = careerDays().length;
    var career = careerDone();
    var careerCount = $('#career-count');
    if (careerCount) careerCount.textContent = career + ' / ' + careerTotal;

    var capTotal = progressData.capstone.length;
    var capDone = capstoneDone();
    $$('#capstone-count, [data-capstone-count]').forEach(function (element) {
      element.textContent = capDone + ' / ' + capTotal;
    });
    setMeter($('#capstone-bar'), capDone, capTotal);

    var status = $('#tracker-status');
    if (status) {
      if (done === 0) {
        status.textContent = 'No days logged yet. Start with Day 01.';
      } else if (done >= 90) {
        status.textContent = 'All 90 core days logged. Finish the capstone and the career phase.';
      } else {
        var next = progressData.days.find(function (day) {
          return day.n <= 90 && !state.days.has(day.id);
        });
        status.textContent = next
          ? 'Next up · Day ' + String(next.n).padStart(2, '0') + ' — ' + next.label
          : 'Keep going. Tick the next day when you can explain it.';
      }
    }
  }

  function updateHome() {
    if (!body.classList.contains('page-home')) return;
    var done = coreDone();
    var label = $('#home-progress-label');
    var pct = $('#home-progress-pct');
    var hint = $('#home-next-hint');
    if (label) label.textContent = done + ' of 90 core days logged';
    if (pct) pct.textContent = Math.round((done / 90) * 100) + '%';
    setMeter($('#home-progress-bar'), done, 90);

    $$('[data-signal-day]').forEach(function (tick) {
      var dayId = 'day-' + String(tick.getAttribute('data-signal-day')).padStart(2, '0');
      tick.classList.toggle('is-logged', state.days.has(dayId));
    });

    var resume = $('#resume-link');
    var resumeLabel = $('#resume-label');
    if (!resume || !resumeLabel) return;

    var lessonByModule = {
      'module-01-networking': { href: 'lesson-01.html', label: 'Lesson 01 — How networks actually work' },
      'module-02-security': { href: 'lesson-02.html', label: 'Lesson 02 — Security fundamentals' }
    };

    var next = progressData.days.find(function (day) {
      return day.n <= 90 && !state.days.has(day.id);
    });

    if (done === 0) {
      resume.href = 'lesson-01.html';
      resumeLabel.textContent = 'Start Lesson 01 — How networks actually work';
      if (hint) hint.textContent = 'Best first move: read the lesson, then do Lab 01.';
      return;
    }

    if (next) {
      var mod = (progressData.modules || []).find(function (m) { return m.slug === next.module; });
      var lesson = lessonByModule[next.module];
      if (lesson && mod && next.n === mod.start) {
        resume.href = lesson.href;
        resumeLabel.textContent = lesson.label;
        if (hint) hint.textContent = 'Next up: Day ' + String(next.n).padStart(2, '0') + ' · ' + next.label;
      } else if (lesson && mod) {
        resume.href = next.module + '.html';
        resumeLabel.textContent = 'Day ' + String(next.n).padStart(2, '0') + ' · ' + next.label;
        if (hint) hint.textContent = 'Resume Module ' + String(mod.n).padStart(2, '0') + ' — ' + mod.title + '. Lesson/lab available.';
      } else {
        resume.href = next.module ? (next.module + '.html') : 'progress.html';
        resumeLabel.textContent = 'Day ' + String(next.n).padStart(2, '0') + ' · ' + next.label;
        if (hint) hint.textContent = mod ? 'Resume Module ' + String(mod.n).padStart(2, '0') + ' — ' + mod.title + '.' : 'Pick up where you left off.';
      }
      return;
    }

    var nextCap = progressData.capstone.find(function (item) {
      return !state.capstone.has(item.id);
    });
    if (nextCap) {
      resume.href = 'capstone.html';
      resumeLabel.textContent = nextCap.mid + ' · ' + nextCap.label;
      if (hint) hint.textContent = 'Core days complete. Finish the MiniSOC milestones.';
    } else {
      resume.href = 'module-10-career.html';
      resumeLabel.textContent = 'Course complete · Open the career module';
      if (hint) hint.textContent = 'Everything logged. Turn the work into a portfolio story.';
    }
  }

  function updateSidebar() {
    var done = coreDone();
    var count = $('#side-progress-count');
    if (count) count.textContent = done + ' / 90';
    setMeter($('#side-progress-bar'), done, 90);
  }

  function syncInputs() {
    $$('input[data-progress-id]').forEach(function (input) {
      var id = input.getAttribute('data-progress-id');
      input.checked = state.days.has(id) || state.capstone.has(id);
    });
  }

  function updateAll() {
    syncInputs();
    updateSidebar();
    updateModuleContainers();
    updateModuleScopes();
    updateGroupSections();
    updateTrackerSummary();
    updateHome();
  }

  function bindProgress() {
    $$('input[data-progress-id]').forEach(function (input) {
      input.addEventListener('change', function () {
        var id = input.getAttribute('data-progress-id');
        if (input.checked) {
          if (capstoneById[id]) state.capstone.add(id);
          else state.days.add(id);
        } else {
          state.days.delete(id);
          state.capstone.delete(id);
        }
        saveState();
        updateAll();
        if (window.CJReflect) window.CJReflect();
      });
    });
  }

  function exportProgress() {
    var payload = {
      version: 1,
      exportedAt: new Date().toISOString(),
      days: Array.from(state.days).sort(),
      capstone: Array.from(state.capstone).sort()
    };
    var blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
    var url = URL.createObjectURL(blob);
    var link = document.createElement('a');
    link.href = url;
    link.download = 'cyber-journey-progress.json';
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.setTimeout(function () {
      URL.revokeObjectURL(url);
    }, 1000);
  }

  function importProgress(file) {
    var reader = new FileReader();
    reader.onload = function () {
      try {
        var parsed = JSON.parse(String(reader.result));
        var days = (parsed.days || []).filter(function (id) {
          return Boolean(dayById[id]);
        });
        var capstone = (parsed.capstone || []).filter(function (id) {
          return Boolean(capstoneById[id]);
        });
        state.days = new Set(days);
        state.capstone = new Set(capstone);
        saveState();
        updateAll();
        var status = $('#tracker-status');
        if (status) {
          status.textContent =
            'Imported ' + days.length + ' days and ' + capstone.length + ' capstone milestones.';
        }
      } catch (error) {
        var status = $('#tracker-status');
        if (status) status.textContent = 'That file is not a valid progress export.';
      }
    };
    reader.readAsText(file);
  }

  function bindTrackerControls() {
    var exportButton = $('#export-progress');
    if (exportButton) exportButton.addEventListener('click', exportProgress);
    var importInput = $('#import-progress');
    if (importInput) {
      importInput.addEventListener('change', function () {
        if (importInput.files && importInput.files[0]) importProgress(importInput.files[0]);
        importInput.value = '';
      });
    }
    var resetButton = $('#reset-progress');
    if (resetButton) {
      resetButton.addEventListener('click', function () {
        if (!window.confirm('Reset all local progress? This cannot be undone.')) return;
        state.days = new Set();
        state.capstone = new Set();
        saveState();
        updateAll();
      });
    }
  }

  /* Theme */

  function updateThemeButton(theme) {
    var button = $('#theme-toggle');
    if (!button) return;
    button.setAttribute(
      'aria-label',
      theme === 'night' ? 'Switch to day mode' : 'Switch to night mode'
    );
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', theme === 'night' ? '#08110e' : '#0f2f26');
  }

  function setTheme(theme) {
    root.setAttribute('data-theme', theme);
    try {
      localStorage.setItem('cj-theme', theme);
    } catch (error) {
      /* Ignore blocked storage. */
    }
    updateThemeButton(theme);
  }

  function bindTheme() {
    updateThemeButton(root.getAttribute('data-theme') || 'day');
    var button = $('#theme-toggle');
    if (!button) return;
    button.addEventListener('click', function () {
      setTheme(root.getAttribute('data-theme') === 'night' ? 'day' : 'night');
    });
  }

  /* Off-canvas navigation */

  var navOpenFocus = null;

  function openNav() {
    if (window.innerWidth > 960) return;
    navOpenFocus = document.activeElement;
    body.classList.add('nav-open');
    var button = $('#nav-toggle');
    var scrim = $('#nav-scrim');
    if (button) button.setAttribute('aria-expanded', 'true');
    if (scrim) scrim.hidden = false;
    var first = $('#nav-close') || $('#sidebar a, #sidebar button');
    if (first) first.focus();
  }

  function closeNav() {
    if (!body.classList.contains('nav-open')) return;
    body.classList.remove('nav-open');
    var button = $('#nav-toggle');
    var scrim = $('#nav-scrim');
    if (button) button.setAttribute('aria-expanded', 'false');
    if (scrim) scrim.hidden = true;
    if (navOpenFocus && typeof navOpenFocus.focus === 'function') navOpenFocus.focus();
    navOpenFocus = null;
  }

  function bindNav() {
    var button = $('#nav-toggle');
    if (button) {
      button.addEventListener('click', function () {
        if (body.classList.contains('nav-open')) closeNav();
        else openNav();
      });
    }
    var scrim = $('#nav-scrim');
    if (scrim) scrim.addEventListener('click', closeNav);
    var closeButton = $('#nav-close');
    if (closeButton) closeButton.addEventListener('click', closeNav);
    var sidebar = $('#sidebar');
    if (sidebar) {
      sidebar.addEventListener('click', function (event) {
        if (event.target.closest('a') && window.innerWidth <= 960) closeNav();
      });
    }
    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && body.classList.contains('nav-open')) closeNav();
    });
    window.addEventListener('resize', function () {
      if (window.innerWidth > 960) closeNav();
    });
  }

  /* Search */

  function bindSearch() {
    var dialog = $('#search-dialog');
    if (!dialog) return;
    var input = $('#search-input');
    var results = $('#search-results');
    var empty = $('#search-empty');
    var opener = null;
    var activeIndex = -1;
    var currentResults = [];
    var index = window.CJ_SEARCH || [];

    var suggestedSlugs = ['start-here', 'roadmap', 'syllabus', 'modules', 'progress', 'resources'];
    var suggested = suggestedSlugs
      .map(function (slug) {
        return index.find(function (doc) {
          return doc.url === slug + '.html';
        });
      })
      .filter(Boolean);

    function matches(doc, terms) {
      var haystack = (
        doc.title +
        ' ' +
        doc.group +
        ' ' +
        doc.description +
        ' ' +
        doc.text
      ).toLowerCase();
      return terms.every(function (term) {
        return haystack.indexOf(term) !== -1;
      });
    }

    function score(doc, terms) {
      var title = doc.title.toLowerCase();
      var group = doc.group.toLowerCase();
      var total = 0;
      terms.forEach(function (term) {
        if (title === term) total += 18;
        else if (title.indexOf(term) !== -1) total += 10;
        if (group.indexOf(term) !== -1) total += 3;
        if (doc.description.toLowerCase().indexOf(term) !== -1) total += 3;
      });
      return total;
    }

    function render(query) {
      var terms = query.trim().toLowerCase().split(/\s+/).filter(Boolean);
      currentResults = [];
      if (!terms.length) {
        currentResults = suggested.slice();
      } else {
        currentResults = index
          .filter(function (doc) {
            return matches(doc, terms);
          })
          .sort(function (a, b) {
            return score(b, terms) - score(a, terms);
          })
          .slice(0, 9);
      }
      activeIndex = currentResults.length ? 0 : -1;
      results.innerHTML = '';

      if (!currentResults.length) {
        empty.hidden = false;
        input.setAttribute('aria-activedescendant', '');
        return;
      }
      empty.hidden = true;
      var label = document.createElement('p');
      label.className = 'search-group-label';
      label.textContent = terms.length ? currentResults.length + ' matches' : 'Jump to';
      results.appendChild(label);

      currentResults.forEach(function (doc, position) {
        var link = document.createElement('a');
        link.className = 'search-result' + (position === 0 ? ' is-active' : '');
        link.href = doc.url;
        link.id = 'search-result-' + position;
        link.setAttribute('role', 'option');
        link.setAttribute('aria-selected', position === 0 ? 'true' : 'false');

        var meta = document.createElement('span');
        meta.className = 'search-result__meta';
        var group = document.createElement('span');
        group.textContent = doc.group;
        var open = document.createElement('span');
        open.textContent = 'Open ↗';
        meta.appendChild(group);
        meta.appendChild(open);

        var title = document.createElement('span');
        title.className = 'search-result__title';
        title.textContent = doc.title;

        var description = document.createElement('span');
        description.className = 'search-result__desc';
        description.textContent = doc.description;

        link.appendChild(meta);
        link.appendChild(title);
        link.appendChild(description);
        link.addEventListener('mouseenter', function () {
          setActive(position, false);
        });
        results.appendChild(link);
      });
      input.setAttribute('aria-activedescendant', 'search-result-0');
    }

    function setActive(position, scroll) {
      if (!currentResults.length) return;
      activeIndex = (position + currentResults.length) % currentResults.length;
      $$('.search-result', results).forEach(function (element, index) {
        var selected = index === activeIndex;
        element.classList.toggle('is-active', selected);
        element.setAttribute('aria-selected', selected ? 'true' : 'false');
      });
      input.setAttribute('aria-activedescendant', 'search-result-' + activeIndex);
      if (scroll) {
        var active = $('#search-result-' + activeIndex);
        if (active) active.scrollIntoView({ block: 'nearest' });
      }
    }

    function open(prefill) {
      if (body.classList.contains('nav-open')) closeNav();
      opener = document.activeElement;
      if (typeof dialog.showModal === 'function' && !dialog.open) {
        dialog.showModal();
      } else {
        dialog.setAttribute('open', '');
      }
      input.value = prefill || '';
      render(input.value);
      window.setTimeout(function () {
        input.focus();
        input.select();
      }, 10);
    }

    function close() {
      if (typeof dialog.close === 'function' && dialog.open) dialog.close();
      else dialog.removeAttribute('open');
      if (opener && typeof opener.focus === 'function') opener.focus();
      opener = null;
    }

    function go() {
      if (activeIndex < 0 || !currentResults[activeIndex]) return;
      window.location.href = currentResults[activeIndex].url;
    }

    var openButton = $('#search-open');
    if (openButton) {
      openButton.addEventListener('click', function () {
        open('');
      });
    }
    $$('[data-open-search]').forEach(function (button) {
      button.addEventListener('click', function () {
        open('');
      });
    });

    document.addEventListener('keydown', function (event) {
      var target = event.target;
      var typing =
        target &&
        (target.tagName === 'INPUT' ||
          target.tagName === 'TEXTAREA' ||
          target.tagName === 'SELECT' ||
          target.isContentEditable);
      if ((event.key === '/' && !typing) || ((event.ctrlKey || event.metaKey) && event.key === 'k')) {
        event.preventDefault();
        open('');
      }
    });

    input.addEventListener('input', function () {
      render(input.value);
    });

    input.addEventListener('keydown', function (event) {
      if (event.key === 'ArrowDown') {
        event.preventDefault();
        setActive(activeIndex + 1, true);
      } else if (event.key === 'ArrowUp') {
        event.preventDefault();
        setActive(activeIndex - 1, true);
      } else if (event.key === 'Enter') {
        event.preventDefault();
        go();
      }
    });

    var closeButton = $('#search-close');
    if (closeButton) closeButton.addEventListener('click', close);
    dialog.addEventListener('keydown', function (event) {
      if (event.key === 'Escape') {
        event.preventDefault();
        close();
      }
    });
    dialog.addEventListener('cancel', function (event) {
      event.preventDefault();
      close();
    });
    dialog.addEventListener('click', function (event) {
      if (event.target === dialog) close();
    });
    dialog.addEventListener('close', function () {
      if (opener && typeof opener.focus === 'function') opener.focus();
      opener = null;
    });
  }

  /* Copy code blocks */

  function copyText(value) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(value);
    }
    return new Promise(function (resolve, reject) {
      var textarea = document.createElement('textarea');
      textarea.value = value;
      textarea.setAttribute('readonly', '');
      textarea.style.position = 'fixed';
      textarea.style.opacity = '0';
      document.body.appendChild(textarea);
      textarea.select();
      try {
        document.execCommand('copy');
        resolve();
      } catch (error) {
        reject(error);
      }
      textarea.remove();
    });
  }

  function bindCopyButtons() {
    $$('.prose pre').forEach(function (pre) {
      var code = pre.querySelector('code');
      if (!code) return;
      var button = document.createElement('button');
      button.type = 'button';
      button.className = 'copy-btn';
      button.textContent = 'Copy';
      button.setAttribute('aria-label', 'Copy this code block');
      button.addEventListener('click', function () {
        copyText(code.textContent).then(
          function () {
            button.textContent = 'Copied';
            button.classList.add('is-copied');
            window.setTimeout(function () {
              button.textContent = 'Copy';
              button.classList.remove('is-copied');
            }, 1600);
          },
          function () {
            button.textContent = 'Select';
          }
        );
      });
      pre.appendChild(button);
    });
  }

  /* Reading progress */

  function bindReadProgress() {
    var bar = $('#read-progress-bar');
    if (!bar) return;
    var ticking = false;
    function update() {
      var max = document.documentElement.scrollHeight - window.innerHeight;
      var value = max > 0 ? (window.scrollY / max) * 100 : 0;
      bar.style.width = Math.min(100, Math.max(0, value)) + '%';
      ticking = false;
    }
    function request() {
      if (ticking) return;
      ticking = true;
      window.requestAnimationFrame(update);
    }
    window.addEventListener('scroll', request, { passive: true });
    window.addEventListener('resize', request);
    update();
  }

  /* Init */

  loadState();
  bindTheme();
  bindNav();
  bindSearch();
  bindProgress();
  bindTrackerControls();
  updateAll();
  bindCopyButtons();
  bindReadProgress();

  window.addEventListener('storage', function (event) {
    if (event.key !== STORAGE_KEY) return;
    loadState();
    updateAll();
  });

  window.CJProgress = {
    get days() {
      return Array.from(state.days);
    },
    get capstone() {
      return Array.from(state.capstone);
    },
    update: updateAll
  };
})();
