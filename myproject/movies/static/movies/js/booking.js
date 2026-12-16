(() => {
  const form = document.querySelector('#seat-form');
  if (!form) return;

  const countSelect = form.querySelector('[name="ticket_count"]');
  const checkboxes = [...form.querySelectorAll('input[name="seats"]')];
  const countSummary = document.querySelector('#ticket-summary');
  const totalSummary = document.querySelector('#total-summary');
  const price = Number(form.dataset.ticketPrice);

  function updateSelection() {
    const checked = checkboxes.filter((checkbox) => checkbox.checked);
    const maximum = Number(countSelect.value);
    checkboxes.forEach((checkbox) => {
      checkbox.disabled = checkbox.dataset.booked === 'true'
        || (!checkbox.checked && checked.length >= maximum);
      checkbox.closest('.seat-item').classList.toggle('is-selected', checkbox.checked);
    });
    countSummary.textContent = `${checked.length} selected`;
    totalSummary.textContent = new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
    }).format(checked.length * price);
  }

  checkboxes.forEach((checkbox) => {
    if (checkbox.disabled) checkbox.dataset.booked = 'true';
    checkbox.addEventListener('change', updateSelection);
  });
  countSelect.addEventListener('change', () => {
    const maximum = Number(countSelect.value);
    checkboxes.filter((checkbox) => checkbox.checked).slice(maximum).forEach((checkbox) => {
      checkbox.checked = false;
    });
    updateSelection();
  });
  updateSelection();
})();
