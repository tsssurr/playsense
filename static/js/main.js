// Main Client-Side Script for ESRB Rating App

document.addEventListener('DOMContentLoaded', () => {
  // 1. Tab Switching Logic for Form Categories
  const tabBtns = document.querySelectorAll('.tab-btn');
  const tabPanes = document.querySelectorAll('.tab-pane');

  tabBtns.forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      const targetId = btn.getAttribute('data-target');

      tabBtns.forEach(b => b.classList.remove('active'));
      tabPanes.forEach(p => p.classList.remove('active'));

      btn.classList.add('active');
      const targetPane = document.getElementById(targetId);
      if (targetPane) {
        targetPane.classList.add('active');
      }
    });
  });

  // 2. Feature Chip Click Handler
  const chips = document.querySelectorAll('.feature-chip');
  chips.forEach(chip => {
    const checkbox = chip.querySelector('input[type="checkbox"]');
    if (!checkbox) return;

    // Set initial active state
    if (checkbox.checked) {
      chip.classList.add('checked');
    }

    checkbox.addEventListener('change', () => {
      if (checkbox.checked) {
        chip.classList.add('checked');
      } else {
        chip.classList.remove('checked');
      }
    });
  });

  // 3. Search Filter in History Table
  const historySearch = document.getElementById('historySearch');
  const historyTable = document.getElementById('historyTable');
  if (historySearch && historyTable) {
    historySearch.addEventListener('input', () => {
      const query = historySearch.value.toLowerCase();
      const rows = historyTable.querySelectorAll('tbody tr');
      rows.forEach(row => {
        const text = row.textContent.toLowerCase();
        row.style.display = text.includes(query) ? '' : 'none';
      });
    });
  }
});

// Helper presets for quick testing
function applyPreset(type) {
  const allCheckboxes = document.querySelectorAll('.feature-chip input[type="checkbox"]');
  allCheckboxes.forEach(cb => {
    cb.checked = false;
    cb.closest('.feature-chip').classList.remove('checked');
  });

  if (type === 'kids') {
    checkFeature('no_descriptors');
  } else if (type === 'teen') {
    checkFeature('violence');
    checkFeature('fantasy_violence');
    checkFeature('mild_language');
    checkFeature('mild_blood');
  } else if (type === 'mature') {
    checkFeature('violence');
    checkFeature('intense_violence');
    checkFeature('blood');
    checkFeature('blood_and_gore');
    checkFeature('language');
    checkFeature('strong_janguage');
    checkFeature('use_of_drugs_and_alcohol');
  }
}

function checkFeature(name) {
  const cb = document.querySelector(`input[name="${name}"]`);
  if (cb) {
    cb.checked = true;
    cb.closest('.feature-chip').classList.add('checked');
  }
}

function resetAllFeatures() {
  const allCheckboxes = document.querySelectorAll('.feature-chip input[type="checkbox"]');
  allCheckboxes.forEach(cb => {
    cb.checked = false;
    cb.closest('.feature-chip').classList.remove('checked');
  });
}
